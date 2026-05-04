"""
Async helpers that compose factories and persist them to DB.

Each function creates the target entity plus all its FK dependencies,
adds everything to the session, and returns the target object.
Pass keyword overrides to customize any field on the target.

Usage:
    product_item = await create_product_item(session, sale_price=1999)
    # ^ also created: brand, size_category, category, product, color, size
"""

from sqlmodel.ext.asyncio.session import AsyncSession

from tests.factories import (
    BrandFactory,
    ProductCategoryFactory,
    ProductColorFactory,
    ProductFactory,
    ProductItemFactory,
    ProductSizeFactory,
    SizeCategoryFactory,
    SupplierFactory,
    SupplyBatchFactory,
)
from src.models.products import (
    Brand,
    Product,
    ProductCategory,
    ProductColor,
    ProductItem,
    ProductSize,
    SizeCategory,
    Supplier,
    SupplyBatch,
)


async def create_brand(session: AsyncSession, **overrides) -> Brand:
    brand = BrandFactory(**overrides)
    session.add(brand)
    await session.flush()
    return brand


async def create_size_category(session: AsyncSession, **overrides) -> SizeCategory:
    obj = SizeCategoryFactory(**overrides)
    session.add(obj)
    await session.flush()
    return obj


async def create_product_color(session: AsyncSession, **overrides) -> ProductColor:
    obj = ProductColorFactory(**overrides)
    session.add(obj)
    await session.flush()
    return obj


async def create_supplier(session: AsyncSession, **overrides) -> Supplier:
    obj = SupplierFactory(**overrides)
    session.add(obj)
    await session.flush()
    return obj


async def create_product_category(
    session: AsyncSession,
    size_category: SizeCategory | None = None,
    **overrides,
) -> ProductCategory:
    if size_category is None:
        size_category = await create_size_category(session)

    obj = ProductCategoryFactory(size_category_id=size_category.id, **overrides)
    session.add(obj)
    await session.flush()
    return obj


async def create_product_size(
    session: AsyncSession,
    category: str = "Clothing",
    **overrides,
) -> ProductSize:
    size_category = SizeCategoryFactory(name=category)
    session.add(size_category)
    await session.flush()

    obj = ProductSizeFactory(category=category, size_category_id=size_category.id, **overrides)
    session.add(obj)
    await session.flush()
    return obj


async def create_product(
    session: AsyncSession,
    brand: Brand | None = None,
    category: ProductCategory | None = None,
    **overrides,
) -> Product:
    if brand is None:
        brand = await create_brand(session)
    if category is None:
        category = await create_product_category(session)

    obj = ProductFactory(
        brand_id=brand.id,
        product_category=category.id,
        **overrides,
    )
    session.add(obj)
    await session.flush()
    return obj


async def create_product_item(
    session: AsyncSession,
    product: Product | None = None,
    color: ProductColor | None = None,
    size: ProductSize | None = None,
    **overrides,
) -> ProductItem:
    if product is None:
        product = await create_product(session)
    if color is None:
        color = await create_product_color(session)
    if size is None:
        size = await create_product_size(session)

    obj = ProductItemFactory(
        product_id=product.id,
        color_id=color.id,
        size_id=size.id,
        **overrides,
    )
    session.add(obj)
    await session.flush()
    return obj


async def create_supply_batch(
    session: AsyncSession,
    product_item: ProductItem | None = None,
    supplier: Supplier | None = None,
    **overrides,
) -> SupplyBatch:
    if product_item is None:
        product_item = await create_product_item(session)
    if supplier is None:
        supplier = await create_supplier(session)

    obj = SupplyBatchFactory(
        product_item_id=product_item.id,
        supplier_id=supplier.id,
        **overrides,
    )
    session.add(obj)
    await session.flush()
    return obj
