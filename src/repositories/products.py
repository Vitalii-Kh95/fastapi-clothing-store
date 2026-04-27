from typing import Protocol
from uuid import UUID

from sqlalchemy import distinct, func, select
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
)


class ProductRepository(Protocol):
    async def search(
        self,
        filters: ProductFilters,
        limit: int,
        offset: int,
    ) -> list[ProductReadModel]: ...

    async def get_by_id(self, product_id: UUID) -> ProductReadModel | None: ...


class SQLProductRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def search(
        self,
        filters: ProductFilters,
        limit: int,
        offset: int,
    ) -> list[ProductReadModel]:
        stmt = (
            select(
                Product.id,
                Product.name,
                Product.description,
                Product.about,
                Product.brand_id,
                Brand.name.label("brand"),
                Product.product_category.label("category_id"),
                ProductCategory.category_name.label("category"),
                func.array_agg(distinct(ProductColor.color_name)).label("colors"),
                func.array_agg(distinct(ProductSize.size_name)).label("sizes"),
                func.min(ProductItem.sale_price).label("min_price"),
                func.bool_or(ProductItem.in_stock > 0).label("in_stock"),
                func.avg(ProductReview.rating).label("avg_rating"),
            )
            .join(Brand, Brand.id == Product.brand_id)
            .join(ProductCategory, ProductCategory.id == Product.product_category)
            .join(ProductItem, ProductItem.product_id == Product.id)
            .join(ProductColor, ProductColor.id == ProductItem.color_id)
            .join(ProductSize, ProductSize.id == ProductItem.size_id)
            .outerjoin(ProductReview, ProductReview.product_id == Product.id)
            .group_by(
                Product.id,
                Product.brand_id,
                Brand.name,
                Product.product_category,
                ProductCategory.category_name,
            )
        )

        # --- filters applied at product level (WHERE before GROUP BY) ---

        if filters.name:
            stmt = stmt.where(Product.name.ilike(f"%{filters.name}%"))

        if filters.category_id:
            stmt = stmt.where(Product.product_category == filters.category_id)

        if filters.brand_ids:
            stmt = stmt.where(Product.brand_id.in_(filters.brand_ids))

        # Subqueries for item-level filters: they decide which products qualify
        # without touching the main join, so aggregated colors/sizes stay complete.

        if filters.colors:
            color_subq = (
                select(ProductItem.product_id)
                .join(ProductColor, ProductColor.id == ProductItem.color_id)
                .where(ProductColor.color_name.in_(filters.colors))
            )
            stmt = stmt.where(Product.id.in_(color_subq))

        if filters.min_price is not None or filters.max_price is not None:
            price_subq = select(ProductItem.product_id)
            if filters.min_price is not None:
                price_subq = price_subq.where(ProductItem.sale_price >= filters.min_price)
            if filters.max_price is not None:
                price_subq = price_subq.where(ProductItem.sale_price <= filters.max_price)
            stmt = stmt.where(Product.id.in_(price_subq))

        if filters.in_stock:
            stock_subq = (
                select(ProductItem.product_id)
                .where(ProductItem.in_stock > 0)
            )
            stmt = stmt.where(Product.id.in_(stock_subq))

        # --- filters on aggregated values (HAVING after GROUP BY) ---

        if filters.min_rating is not None:
            stmt = stmt.having(func.avg(ProductReview.rating) >= filters.min_rating)

        stmt = stmt.limit(limit).offset(offset)

        result = await self._session.execute(stmt)
        return [_row_to_model(row) for row in result.all()]

    async def get_by_id(self, product_id: UUID) -> ProductReadModel | None:
        raise NotImplementedError


def _row_to_model(row) -> ProductReadModel:
    return ProductReadModel(
        id=row.id,
        name=row.name,
        description=row.description,
        brand_id=row.brand_id,
        brand=row.brand,
        category_id=row.category_id,
        category=row.category,
        colors=row.colors or [],
        sizes=row.sizes or [],
        min_price=row.min_price,
        in_stock=row.in_stock or False,
        avg_rating=row.avg_rating,
        about=row.about or {},
    )
