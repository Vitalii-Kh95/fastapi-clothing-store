from src.models.products import Product
from tests.factories import (
    BrandFactory,
    ProductCategoryFactory,
    ProductColorFactory,
    ProductFactory,
    ProductItemFactory,
    ProductSizeFactory,
    SizeCategoryFactory,
)

# ── Helpers ───────────────────────────────────────────────────────────────────


async def make_product(session_factory, **kwargs) -> Product:
    async with session_factory() as session:
        size_cat = SizeCategoryFactory()
        session.add(size_cat)
        await session.flush()

        brand = BrandFactory(
            **{"name": kwargs["brand_name"]} if "brand_name" in kwargs else {}
        )
        category = ProductCategoryFactory(
            size_category_id=size_cat.id,
            **{"category_name": kwargs["category_name"]}
            if "category_name" in kwargs
            else {},
        )
        color = ProductColorFactory(
            **{"color_name": kwargs["color_name"]} if "color_name" in kwargs else {}
        )
        size = ProductSizeFactory(
            category=size_cat.name,
            size_category_id=size_cat.id,
            **{"size_name": kwargs["size_name"]} if "size_name" in kwargs else {},
        )
        session.add_all([brand, category, color, size])
        await session.flush()

        product = ProductFactory(
            brand_id=brand.id,
            product_category_id=category.id,
            **{"name": kwargs["name"]} if "name" in kwargs else {},
        )
        session.add(product)
        await session.flush()

        session.add(
            ProductItemFactory(
                product_id=product.id,
                color_id=color.id,
                size_id=size.id,
                **{
                    k: kwargs[k]
                    for k in ("sale_price", "in_stock", "original_price")
                    if k in kwargs
                },
            )
        )
        await session.commit()
        await session.refresh(product)
        return product


# ── Tests: basic ──────────────────────────────────────────────────────────────


async def test_empty_list(client):
    response = await client.get("/products")
    assert response.status_code == 200
    assert response.json()["data"] == []


async def test_returns_all_products(client, session_factory):
    await make_product(session_factory, name="Shirt")
    await make_product(session_factory, name="Pants")
    assert len((await client.get("/products")).json()["data"]) == 2


# ── Tests: pagination ─────────────────────────────────────────────────────────


async def test_pagination_default_page_size(client, session_factory):
    for i in range(25):
        await make_product(session_factory, name=f"Product {i}")
    assert len((await client.get("/products")).json()["data"]) == 20


async def test_pagination_page_2(client, session_factory):
    for i in range(25):
        await make_product(session_factory, name=f"Product {i}")
    data = (await client.get("/products?page[number]=2&page[size]=10")).json()
    assert len(data["data"]) == 10


async def test_pagination_last_page_partial(client, session_factory):
    for _ in range(7):
        await make_product(session_factory)
    assert len((await client.get("/products?page[number]=2&page[size]=5")).json()["data"]) == 2
