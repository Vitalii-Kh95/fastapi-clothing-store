from typing import TYPE_CHECKING, Protocol
from uuid import UUID

from sqlalchemy import func
from sqlmodel import col, select
from sqlmodel.ext.asyncio.session import AsyncSession

from src.app.schemas import ProductFilters, ProductReadModel
from src.models.products import (
    Product,
    ProductCategory,
    ProductColor,
    ProductImage,
    ProductItem,
    ProductProductTag,
    ProductReview,
    ProductSize,
    ProductTag,
    SizeCategory,
)

from ..database import DEFAULT_SESSION_FACTORY

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import async_sessionmaker
    from sqlmodel.ext.asyncio.session import AsyncSession


class ProductRepository(Protocol):
    async def search(
        self,
        filters: ProductFilters,
        limit: int,
        offset: int,
    ) -> list[ProductReadModel]: ...

    async def get_by_id(self, product_id: UUID) -> ProductReadModel | None: ...

    async def get_filter_config(self) -> list[dict]: ...


class SQLProductRepository:
    def __init__(
        self,
        session_factory: "async_sessionmaker[AsyncSession]" = DEFAULT_SESSION_FACTORY,
    ):
        self.session_factory = session_factory

    async def search(
        self,
        filters: ProductFilters,
        limit: int,
        offset: int,
    ) -> list[ProductReadModel]:
        async with self.session_factory() as session:
            thumbnail_subq = (
                select(col(ProductImage.image_path))
                .join(
                    ProductItem,
                    col(ProductItem.id) == col(ProductImage.product_item_id),
                )
                .where(col(ProductItem.product_id) == col(Product.id))
                .order_by(col(ProductImage.sort_order))
                .limit(1)
                .correlate(Product)
                .scalar_subquery()
            )

            original_price_subq = (
                select(col(ProductItem.original_price))
                .where(col(ProductItem.product_id) == col(Product.id))
                .order_by(col(ProductItem.sale_price))
                .limit(1)
                .correlate(Product)
                .scalar_subquery()
            )

            stmt = (
                select(  # type: ignore[call-overload]
                    col(Product.id),
                    col(Product.slug),
                    col(Product.name),
                    thumbnail_subq.label("thumbnail"),
                    func.min(col(ProductItem.sale_price)).label("min_price"),
                    original_price_subq.label("original_price"),
                    func.avg(col(ProductReview.rating)).label("avg_rating"),
                )
                .join(ProductItem, col(ProductItem.product_id) == col(Product.id))
                .outerjoin(
                    ProductReview, col(ProductReview.product_id) == col(Product.id)
                )
                .group_by(col(Product.id), col(Product.slug), col(Product.name))
            )

            if filters.name:
                stmt = stmt.where(col(Product.name).ilike(f"%{filters.name}%"))

            if filters.category_ids:
                stmt = stmt.where(
                    col(Product.product_category_id).in_(filters.category_ids)
                )

            if filters.brand_ids:
                stmt = stmt.where(col(Product.brand_id).in_(filters.brand_ids))

            if filters.in_stock:
                stmt = stmt.where(
                    select(col(ProductItem.product_id))
                    .where(col(ProductItem.product_id) == col(Product.id))
                    .where(col(ProductItem.in_stock) > 0)
                    .correlate(Product)
                    .exists()
                )

            if filters.colors:
                color_subq = (
                    select(col(ProductItem.product_id))
                    .join(
                        ProductColor, col(ProductColor.id) == col(ProductItem.color_id)
                    )
                    .where(col(ProductColor.color_name).in_(filters.colors))
                )
                stmt = stmt.where(col(Product.id).in_(color_subq))

            if filters.sizes:
                size_subq = (
                    select(col(ProductItem.product_id))
                    .join(ProductSize, col(ProductSize.id) == col(ProductItem.size_id))
                    .where(col(ProductSize.size_name).in_(filters.sizes))
                )
                stmt = stmt.where(col(Product.id).in_(size_subq))

            if filters.min_price is not None or filters.max_price is not None:
                price_subq = select(col(ProductItem.product_id))
                if filters.min_price is not None:
                    price_subq = price_subq.where(
                        col(ProductItem.sale_price) >= filters.min_price
                    )
                if filters.max_price is not None:
                    price_subq = price_subq.where(
                        col(ProductItem.sale_price) <= filters.max_price
                    )
                stmt = stmt.where(col(Product.id).in_(price_subq))

            if filters.discount:
                discount_subq = select(col(ProductItem.product_id)).where(
                    col(ProductItem.original_price).is_not(None)
                )
                stmt = stmt.where(col(Product.id).in_(discount_subq))

            if filters.min_rating is not None:
                stmt = stmt.having(
                    func.avg(col(ProductReview.rating)) >= filters.min_rating
                )

            if filters.tags:
                tag_subq = (
                    select(col(Product.id))
                    .join(
                        ProductProductTag,
                        col(ProductProductTag.product_id) == col(Product.id),
                    )
                    .join(
                        ProductTag, col(ProductTag.id) == col(ProductProductTag.tag_id)
                    )
                    .where(col(ProductTag.name).in_(filters.tags))
                )
                stmt = stmt.where(col(Product.id).in_(tag_subq))

            # pagination
            stmt = stmt.limit(limit).offset(offset)

            rows = (await session.exec(stmt)).all()
            return [_row_to_model(row) for row in rows]

    async def get_filter_config(self) -> list[dict]:
        async with self.session_factory() as session:
            rows = (
                await session.exec(
                    select(
                        col(ProductCategory.id),
                        col(ProductCategory.category_name),
                        col(ProductCategory.size_category_id),
                        col(ProductSize.size_name),
                    )
                    .join(
                        SizeCategory,
                        col(SizeCategory.id) == col(ProductCategory.size_category_id),
                    )
                    .join(
                        ProductSize,
                        col(ProductSize.size_category_id) == col(SizeCategory.id),
                    )
                    .order_by(col(ProductCategory.id), col(ProductSize.sort_order))
                )
            ).all()

            categories: dict[UUID, dict] = {}
            for category_id, category_name, size_category_id, size_name in rows:
                if category_id is None:
                    continue
                if category_id not in categories:
                    categories[category_id] = {
                        "id": category_id,
                        "name": category_name,
                        "size_category_id": size_category_id,
                        "sizes": [],
                    }
                categories[category_id]["sizes"].append(size_name)

            return list(categories.values())

    async def get_by_id(self, product_id: UUID) -> ProductReadModel | None:
        raise NotImplementedError


def _row_to_model(row) -> ProductReadModel:
    return ProductReadModel(
        slug=row.slug,
        name=row.name,
        thumbnail=row.thumbnail,
        min_price=row.min_price,
        original_price=row.original_price,
        avg_rating=row.avg_rating,
    )
