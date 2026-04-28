from datetime import datetime, timezone
from uuid import UUID

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from src.app.products_router import get_product_service, products_router
from src.models.auth import UserProfile
from src.models.products import (
    Brand,
    Product,
    ProductCategory,
    ProductColor,
    ProductItem,
    ProductReview,
    ProductSize,
    SizeCategory,
)
from src.services.products import ProductService

# ── Helpers ───────────────────────────────────────────────────────────────────


async def make_product(session_factory, **kwargs) -> Product:
    async with session_factory() as session:
        size_cat = SizeCategory(name="General")
        session.add(size_cat)
        await session.flush()

        brand = Brand(name=kwargs.get("brand_name", "Test Brand"), description="")
        category = ProductCategory(
            category_name=kwargs.get("category_name", "Test Category"),
            category_image="",
            category_description="",
            size_category_id=size_cat.id,
        )
        color = ProductColor(
            color_name=kwargs.get("color_name", "black"),
            color_code="#000000",
            sort_order=1,
        )
        size = ProductSize(
            size_name=kwargs.get("size_name", "M"),
            sort_order=1,
            size_category_id=size_cat.id,
        )
        session.add_all([brand, category, color, size])
        await session.flush()

        product = Product(
            name=kwargs.get("name", "Test Product"),
            description="A description",
            brand_id=brand.id,
            product_category=category.id,
        )
        session.add(product)
        await session.flush()

        session.add(ProductItem(
            product_id=product.id,
            color_id=color.id,
            size_id=size.id,
            sale_price=kwargs.get("sale_price", 2000),
            in_stock=kwargs.get("in_stock", 1),
            sku=f"SKU-{product.id}",
        ))
        await session.commit()
        await session.refresh(product)
        return product


async def add_review(session_factory, product_id: UUID, rating: int) -> None:
    async with session_factory() as session:
        user = UserProfile(phone_number=f"+{product_id.int % 10**11}", full_name="Reviewer")
        session.add(user)
        await session.flush()

        session.add(ProductReview(
            rating=rating,
            text="review text",
            created_at=datetime.now(timezone.utc),
            user_profile_id=user.id,
            product_id=product_id,
        ))
        await session.commit()


# ── Fixture ───────────────────────────────────────────────────────────────────


@pytest.fixture
async def products_client(session_factory):
    app = FastAPI()
    app.include_router(products_router)
    app.dependency_overrides[get_product_service] = lambda: ProductService(session_factory)

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://x") as client:
        yield client, session_factory


# ── Tests: basic ──────────────────────────────────────────────────────────────


async def test_empty_list(products_client):
    client, _ = products_client
    response = await client.get("/products")
    assert response.status_code == 200
    assert response.json() == []


async def test_returns_all_products(products_client):
    client, sf = products_client
    await make_product(sf, name="Shirt")
    await make_product(sf, name="Pants")
    assert len((await client.get("/products")).json()) == 2


# ── Tests: filters ────────────────────────────────────────────────────────────


async def test_filter_by_name(products_client):
    client, sf = products_client
    await make_product(sf, name="Blue Shirt")
    await make_product(sf, name="Red Pants")
    data = (await client.get("/products?name=shirt")).json()
    assert len(data) == 1
    assert data[0]["name"] == "Blue Shirt"


async def test_filter_by_name_is_case_insensitive(products_client):
    client, sf = products_client
    await make_product(sf, name="Blue Shirt")
    await make_product(sf, name="Red Pants")
    assert len((await client.get("/products?name=SHIRT")).json()) == 1


async def test_filter_by_color(products_client):
    client, sf = products_client
    await make_product(sf, name="Red Shirt", color_name="red")
    await make_product(sf, name="Blue Shirt", color_name="blue")
    data = (await client.get("/products?color=red")).json()
    assert len(data) == 1
    assert data[0]["name"] == "Red Shirt"


async def test_filter_by_multiple_colors_returns_any_match(products_client):
    client, sf = products_client
    await make_product(sf, name="Red", color_name="red")
    await make_product(sf, name="Blue", color_name="blue")
    await make_product(sf, name="Green", color_name="green")
    assert len((await client.get("/products?color=red&color=blue")).json()) == 2


async def test_filter_by_brand(products_client):
    client, sf = products_client
    nike = await make_product(sf, name="Nike Shirt", brand_name="Nike")
    await make_product(sf, name="Adidas Shirt", brand_name="Adidas")
    data = (await client.get(f"/products?brand_id={nike.brand_id}")).json()
    assert len(data) == 1
    assert data[0]["name"] == "Nike Shirt"


async def test_filter_by_category(products_client):
    client, sf = products_client
    shirt = await make_product(sf, name="Shirt", category_name="Shirts")
    await make_product(sf, name="Pants", category_name="Pants")
    data = (await client.get(f"/products?category_id={shirt.product_category}")).json()
    assert len(data) == 1
    assert data[0]["name"] == "Shirt"


async def test_filter_by_min_price(products_client):
    client, sf = products_client
    await make_product(sf, name="Cheap", sale_price=500)
    await make_product(sf, name="Expensive", sale_price=5000)
    data = (await client.get("/products?min_price=1000")).json()
    assert len(data) == 1
    assert data[0]["name"] == "Expensive"


async def test_filter_by_max_price(products_client):
    client, sf = products_client
    await make_product(sf, name="Cheap", sale_price=500)
    await make_product(sf, name="Expensive", sale_price=5000)
    data = (await client.get("/products?max_price=1000")).json()
    assert len(data) == 1
    assert data[0]["name"] == "Cheap"


async def test_filter_by_price_range(products_client):
    client, sf = products_client
    await make_product(sf, name="Very Cheap", sale_price=200)
    await make_product(sf, name="Mid Range", sale_price=2000)
    await make_product(sf, name="Expensive", sale_price=8000)
    data = (await client.get("/products?min_price=1000&max_price=5000")).json()
    assert len(data) == 1
    assert data[0]["name"] == "Mid Range"


async def test_filter_in_stock_excludes_out_of_stock(products_client):
    client, sf = products_client
    await make_product(sf, name="Available", in_stock=1)
    await make_product(sf, name="Sold Out", in_stock=0)
    data = (await client.get("/products?in_stock=true")).json()
    assert len(data) == 1
    assert data[0]["name"] == "Available"


async def test_no_in_stock_filter_returns_all(products_client):
    client, sf = products_client
    await make_product(sf, name="Available", in_stock=1)
    await make_product(sf, name="Sold Out", in_stock=0)
    assert len((await client.get("/products")).json()) == 2


async def test_filter_by_min_rating(products_client):
    client, sf = products_client
    great = await make_product(sf, name="Great")
    ok = await make_product(sf, name="OK")
    await make_product(sf, name="No Reviews")
    await add_review(sf, great.id, rating=5)
    await add_review(sf, ok.id, rating=3)
    data = (await client.get("/products?min_rating=4.0")).json()
    assert len(data) == 1
    assert data[0]["name"] == "Great"


# ── Tests: pagination ─────────────────────────────────────────────────────────


async def test_pagination_default_page_size(products_client):
    client, sf = products_client
    for i in range(25):
        await make_product(sf, name=f"Product {i}")
    assert len((await client.get("/products")).json()) == 20


async def test_pagination_page_2(products_client):
    client, sf = products_client
    for i in range(25):
        await make_product(sf, name=f"Product {i}")
    data = (await client.get("/products?page=2&page_size=10")).json()
    assert len(data) == 10


async def test_pagination_last_page_partial(products_client):
    client, sf = products_client
    for _ in range(7):
        await make_product(sf)
    assert len((await client.get("/products?page=2&page_size=5")).json()) == 2
