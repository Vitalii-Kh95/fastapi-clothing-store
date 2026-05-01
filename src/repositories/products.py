from collections import defaultdict
from typing import TYPE_CHECKING, Protocol
from uuid import UUID

from sqlalchemy import func
from sqlmodel import col, select
from sqlmodel.ext.asyncio.session import AsyncSession

from src.app.schemas import ProductFilters, ProductReadModel
from src.models.products import (
    Brand,
    Product,
    ProductCategory,
    ProductColor,
    ProductItem,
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
            stmt = (
                select(  # type: ignore[call-overload]
                    col(Product.id),
                    col(Product.name),
                    col(Product.description),
                    col(Product.gender),
                    col(Product.created_at),
                    col(Product.about),
                    col(Product.brand_id),
                    col(Brand.name).label("brand"),
                    col(Product.product_category).label("category_id"),
                    col(ProductCategory.category_name).label("category"),
                    func.min(col(ProductItem.sale_price)).label("min_price"),
                    func.max(col(ProductItem.in_stock)).label("max_in_stock"),
                    func.avg(col(ProductReview.rating)).label("avg_rating"),
                )
                .join(Brand, col(Brand.id) == col(Product.brand_id))
                .join(
                    ProductCategory,
                    col(ProductCategory.id) == col(Product.product_category),
                )
                # .join(ProductTag, col(ProductTag.product_id) == col(Product.id))
                .join(ProductItem, col(ProductItem.product_id) == col(Product.id))
                .outerjoin(
                    ProductReview, col(ProductReview.product_id) == col(Product.id)
                )
                .group_by(
                    col(Product.id),
                    col(Product.name),
                    col(Product.description),
                    col(Product.about),
                    col(Product.brand_id),
                    col(Brand.name),
                    col(Product.product_category),
                    col(ProductCategory.category_name),
                )
            )

            if filters.name:
                stmt = stmt.where(col(Product.name).ilike(f"%{filters.name}%"))

            if filters.category_id:
                stmt = stmt.where(col(Product.product_category) == filters.category_id)

            if filters.brand_ids:
                stmt = stmt.where(col(Product.brand_id).in_(filters.brand_ids))

            if filters.colors:
                color_subq = (
                    select(col(ProductItem.product_id))
                    .join(
                        ProductColor, col(ProductColor.id) == col(ProductItem.color_id)
                    )
                    .where(col(ProductColor.color_name).in_(filters.colors))
                )
                stmt = stmt.where(col(Product.id).in_(color_subq))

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

            if filters.in_stock:
                stock_subq = select(col(ProductItem.product_id)).where(
                    col(ProductItem.in_stock) > 0
                )
                stmt = stmt.where(col(Product.id).in_(stock_subq))

            if filters.min_rating is not None:
                stmt = stmt.having(
                    func.avg(col(ProductReview.rating)) >= filters.min_rating
                )

            stmt = stmt.limit(limit).offset(offset)

            rows = (await session.exec(stmt)).all()

            if not rows:
                return []

            product_ids = [row.id for row in rows]

            color_rows = (
                await session.exec(
                    select(col(ProductItem.product_id), col(ProductColor.color_name))
                    .join(
                        ProductColor, col(ProductColor.id) == col(ProductItem.color_id)
                    )
                    .where(col(ProductItem.product_id).in_(product_ids))
                    .distinct()
                )
            ).all()

            size_rows = (
                await session.exec(
                    select(col(ProductItem.product_id), col(ProductSize.size_name))
                    .join(ProductSize, col(ProductSize.id) == col(ProductItem.size_id))
                    .where(col(ProductItem.product_id).in_(product_ids))
                    .distinct()
                )
            ).all()

            colors_by_product: dict[UUID, list[str]] = defaultdict(list)
            for row in color_rows:
                colors_by_product[row.product_id].append(row.color_name)

            sizes_by_product: dict[UUID, list[str]] = defaultdict(list)
            for row in size_rows:
                sizes_by_product[row.product_id].append(row.size_name)

            return [
                _row_to_model(row, colors_by_product[row.id], sizes_by_product[row.id])
                for row in rows
            ]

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
                    .join(SizeCategory, col(SizeCategory.id) == col(ProductCategory.size_category_id))
                    .join(ProductSize, col(ProductSize.size_category_id) == col(SizeCategory.id))
                    .order_by(col(ProductCategory.id), col(ProductSize.sort_order))
                )
            ).all()

            categories: dict[UUID, dict] = {}
            for row in rows:
                if row.id not in categories:
                    categories[row.id] = {
                        "id": row.id,
                        "name": row.category_name,
                        "size_category_id": row.size_category_id,
                        "sizes": [],
                    }
                categories[row.id]["sizes"].append(row.size_name)

            return list(categories.values())

    async def get_by_id(self, product_id: UUID) -> ProductReadModel | None:
        raise NotImplementedError


def _row_to_model(row, colors: list[str], sizes: list[str]) -> ProductReadModel:
    return ProductReadModel(
        id=row.id,
        name=row.name,
        description=row.description,
        brand_id=row.brand_id,
        brand=row.brand,
        category_id=row.category_id,
        category=row.category,
        colors=colors,
        sizes=sizes,
        min_price=row.min_price,
        in_stock=(row.max_in_stock or 0) > 0,
        avg_rating=row.avg_rating,
        about=row.about or {},
    )
