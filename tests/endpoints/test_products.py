from uuid import UUID

from httpx import AsyncClient

from src.models.products import Product, ProductProductTag, ProductTag
from tests.factories import (
    BrandFactory,
    ProductCategoryFactory,
    ProductColorFactory,
    ProductFactory,
    ProductItemFactory,
    ProductReviewFactory,
    ProductSizeFactory,
    ProductTagFactory,
    SizeCategoryFactory,
    UserProfileFactory,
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


async def add_tag(session_factory, product_id: UUID, tag_name: str) -> ProductTag:
    async with session_factory() as session:
        tag = ProductTagFactory(name=tag_name)
        session.add(tag)
        await session.flush()
        session.add(ProductProductTag(product_id=product_id, tag_id=tag.id))
        await session.commit()
        return tag


async def add_review(session_factory, product_id: UUID, rating: int) -> None:
    async with session_factory() as session:
        user = UserProfileFactory()
        session.add(user)
        await session.flush()

        session.add(
            ProductReviewFactory(
                user_profile_id=user.id,
                product_id=product_id,
                rating=rating,
            )
        )
        await session.commit()


# ── Tests: basic ──────────────────────────────────────────────────────────────


async def test_empty_list(client):
    response = await client.get("/products")
    assert response.status_code == 200
    assert response.json() == []


async def test_returns_all_products(client, session_factory):
    await make_product(session_factory, name="Shirt")
    await make_product(session_factory, name="Pants")
    assert len((await client.get("/products")).json()) == 2


# ── Tests: filters ────────────────────────────────────────────────────────────


async def test_filter_by_name(client, session_factory):
    await make_product(session_factory, name="Blue Shirt")
    await make_product(session_factory, name="Red Pants")
    data = (await client.get("/products?name=shirt")).json()
    assert len(data) == 1
    assert data[0]["name"] == "Blue Shirt"


async def test_filter_by_brand(client, session_factory):
    nike = await make_product(session_factory, name="Nike Shirt", brand_name="Nike")
    await make_product(session_factory, name="Adidas Shirt", brand_name="Adidas")
    data = (await client.get(f"/products?brand_id={nike.brand_id}")).json()
    assert len(data) == 1
    assert data[0]["name"] == "Nike Shirt"


async def test_filter_by_multiple_brands_returns_any_match(client, session_factory):
    nike = await make_product(session_factory, name="Nike Shirt", brand_name="Nike")
    adidas = await make_product(
        session_factory, name="Adidas Shirt", brand_name="Adidas"
    )
    await make_product(session_factory, name="Puma Shirt", brand_name="Puma")
    data = (
        await client.get(
            f"/products?brand_id={nike.brand_id}&brand_id={adidas.brand_id}"
        )
    ).json()
    assert len(data) == 2
    assert {d["name"] for d in data} == {"Nike Shirt", "Adidas Shirt"}


async def test_filter_by_category(client, session_factory):
    shirt = await make_product(session_factory, name="Shirt", category_name="Shirts")
    await make_product(session_factory, name="Pants", category_name="Pants")
    data = (
        await client.get(f"/products?category_id={shirt.product_category_id}")
    ).json()
    assert len(data) == 1
    assert data[0]["name"] == "Shirt"


async def test_filter_by_multiple_categories_returns_any_match(client, session_factory):
    shirt = await make_product(session_factory, name="Shirt", category_name="Shirts")
    pants = await make_product(session_factory, name="Pants", category_name="Pants")
    await make_product(session_factory, name="Hat", category_name="Hats")
    data = (
        await client.get(
            f"/products?category_id={shirt.product_category_id}&category_id={pants.product_category_id}"
        )
    ).json()
    assert len(data) == 2
    assert {d["name"] for d in data} == {"Shirt", "Pants"}


async def test_filter_by_color(client, session_factory):
    await make_product(session_factory, name="Red Shirt", color_name="red")
    await make_product(session_factory, name="Blue Shirt", color_name="blue")
    data = (await client.get("/products?color=red")).json()
    assert len(data) == 1
    assert data[0]["name"] == "Red Shirt"


async def test_filter_by_multiple_colors_returns_any_match(client, session_factory):
    await make_product(session_factory, name="Red", color_name="red")
    await make_product(session_factory, name="Blue", color_name="blue")
    await make_product(session_factory, name="Green", color_name="green")
    assert len((await client.get("/products?color=red&color=blue")).json()) == 2


async def test_filter_by_size(client: AsyncClient, session_factory):
    await make_product(session_factory, name="Small Shirt", size_name="S")
    await make_product(session_factory, name="Large Shirt", size_name="L")
    data = (await client.get("/products?size=S")).json()
    assert len(data) == 1
    assert data[0]["name"] == "Small Shirt"


async def test_filter_by_multiple_sizes_returns_any_match(client, session_factory):
    await make_product(session_factory, name="Small", size_name="S")
    await make_product(session_factory, name="Medium", size_name="M")
    await make_product(session_factory, name="Large", size_name="L")
    assert len((await client.get("/products?size=S&size=M")).json()) == 2


async def test_filter_by_min_price(client, session_factory):
    await make_product(session_factory, name="Cheap", sale_price=500)
    await make_product(session_factory, name="Expensive", sale_price=5000)
    data = (await client.get("/products?min_price=1000")).json()
    assert len(data) == 1
    assert data[0]["name"] == "Expensive"


async def test_filter_by_max_price(client, session_factory):
    await make_product(session_factory, name="Cheap", sale_price=500)
    await make_product(session_factory, name="Expensive", sale_price=5000)
    data = (await client.get("/products?max_price=1000")).json()
    assert len(data) == 1
    assert data[0]["name"] == "Cheap"


async def test_filter_by_price_range(client, session_factory):
    await make_product(session_factory, name="Very Cheap", sale_price=200)
    await make_product(session_factory, name="Mid Range", sale_price=2000)
    await make_product(session_factory, name="Expensive", sale_price=8000)
    data = (await client.get("/products?min_price=1000&max_price=5000")).json()
    assert len(data) == 1
    assert data[0]["name"] == "Mid Range"


async def test_filter_in_stock_excludes_out_of_stock(client, session_factory):
    await make_product(session_factory, name="Available", in_stock=1)
    await make_product(session_factory, name="Sold Out", in_stock=0)
    data = (await client.get("/products?in_stock=true")).json()
    assert len(data) == 1
    assert data[0]["name"] == "Available"


async def test_no_in_stock_filter_returns_all(client, session_factory):
    await make_product(session_factory, name="Available", in_stock=1)
    await make_product(session_factory, name="Sold Out", in_stock=0)
    assert len((await client.get("/products")).json()) == 2


async def test_explicit_no_in_stock_filter_returns_all(client, session_factory):
    await make_product(session_factory, name="Available", in_stock=1)
    await make_product(session_factory, name="Sold Out", in_stock=0)
    assert len((await client.get("/products?in_stock=false")).json()) == 2


async def test_filter_by_min_rating(client, session_factory):
    great = await make_product(session_factory, name="Great")
    ok = await make_product(session_factory, name="OK")
    await make_product(session_factory, name="No Reviews")

    assert great.id is not None and ok.id is not None
    await add_review(session_factory, great.id, rating=5)
    await add_review(session_factory, ok.id, rating=3)
    data = (await client.get("/products?min_rating=4.0")).json()
    assert len(data) == 1
    assert data[0]["name"] == "Great"


async def test_filter_discount_shows_only_discounted(client, session_factory):
    await make_product(
        session_factory, name="On Sale", original_price=5000, sale_price=3000
    )
    await make_product(session_factory, name="Full Price")
    data = (await client.get("/products?discount=true")).json()
    assert len(data) == 1
    assert data[0]["name"] == "On Sale"


async def test_no_discount_filter_returns_all(client, session_factory):
    await make_product(
        session_factory, name="On Sale", original_price=5000, sale_price=3000
    )
    await make_product(session_factory, name="Full Price")
    assert len((await client.get("/products")).json()) == 2


async def test_filter_by_tag(client, session_factory):
    summer = await make_product(session_factory, name="Summer Dress")
    await make_product(session_factory, name="Winter Coat")
    assert summer.id is not None
    await add_tag(session_factory, summer.id, "summer")
    data = (await client.get("/products?tag=summer")).json()
    assert len(data) == 1
    assert data[0]["name"] == "Summer Dress"


async def test_filter_by_multiple_tags_returns_any_match(client, session_factory):
    summer = await make_product(session_factory, name="Summer Dress")
    sale = await make_product(session_factory, name="Sale Jacket")
    await make_product(session_factory, name="Regular Pants")
    assert summer.id is not None and sale.id is not None
    await add_tag(session_factory, summer.id, "summer")
    await add_tag(session_factory, sale.id, "sale")
    data = (await client.get("/products?tag=summer&tag=sale")).json()
    assert len(data) == 2
    assert {d["name"] for d in data} == {"Summer Dress", "Sale Jacket"}


async def test_filter_has_review_excludes_products_without_reviews(
    client, session_factory
):
    reviewed = await make_product(session_factory, name="Reviewed")
    await make_product(session_factory, name="No Reviews")
    assert reviewed.id is not None
    await add_review(session_factory, reviewed.id, rating=4)
    body = (await client.get("/products?has_review=true")).json()
    names = {item["attributes"]["name"] for item in body["data"]}
    assert names == {"Reviewed"}


async def test_no_has_review_filter_returns_all(client, session_factory):
    reviewed = await make_product(session_factory, name="Reviewed")
    await make_product(session_factory, name="No Reviews")
    assert reviewed.id is not None
    await add_review(session_factory, reviewed.id, rating=4)
    body = (await client.get("/products")).json()
    assert len(body["data"]) == 2


# ── Tests: pagination ─────────────────────────────────────────────────────────


async def test_pagination_default_page_size(client, session_factory):
    for i in range(25):
        await make_product(session_factory, name=f"Product {i}")
    assert len((await client.get("/products")).json()) == 20


async def test_pagination_page_2(client, session_factory):
    for i in range(25):
        await make_product(session_factory, name=f"Product {i}")
    data = (await client.get("/products?page=2&page_size=10")).json()
    assert len(data) == 10


async def test_pagination_last_page_partial(client, session_factory):
    for _ in range(7):
        await make_product(session_factory)
    assert len((await client.get("/products?page=2&page_size=5")).json()) == 2
