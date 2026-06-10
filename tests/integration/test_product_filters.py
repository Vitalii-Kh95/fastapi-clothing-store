"""
Integration tests for product filter logic.

Tests call SQLProductRepository.search() directly — no HTTP layer — to verify
filter behavior in isolation from response serialization.
"""
from uuid import UUID

import pytest

from src.app.schemas import ProductFilters
from src.models.products import Product, ProductProductTag, ProductTag
from src.services.products_repo import SQLProductRepository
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

# ── Fixtures & helpers ────────────────────────────────────────────────────────


@pytest.fixture
def repo(session_factory):
    """SQLProductRepository wired to the test database."""
    return SQLProductRepository(session_factory)


def f(**kwargs) -> ProductFilters:
    """Build ProductFilters with explicit empty lists for all multi-value params."""
    defaults: dict = {"category_id": [], "color": [], "size": [], "brand_id": [], "tag": []}
    defaults.update(kwargs)
    return ProductFilters(**defaults)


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


async def result_names(repo: SQLProductRepository, filters: ProductFilters) -> set[str]:
    results, _ = await repo.search(filters, limit=100, offset=0)
    return {r.name for r in results}


# ── Tests ─────────────────────────────────────────────────────────────────────


async def test_filter_by_name(repo, session_factory):
    await make_product(session_factory, name="Blue Shirt")
    await make_product(session_factory, name="Red Pants")
    assert await result_names(repo, f(name="shirt")) == {"Blue Shirt"}


async def test_filter_by_brand(repo, session_factory):
    nike = await make_product(session_factory, name="Nike Shirt", brand_name="Nike")
    await make_product(session_factory, name="Adidas Shirt", brand_name="Adidas")
    assert await result_names(repo, f(brand_id=[nike.brand_id])) == {"Nike Shirt"}


async def test_filter_by_multiple_brands_returns_any_match(repo, session_factory):
    nike = await make_product(session_factory, name="Nike Shirt", brand_name="Nike")
    adidas = await make_product(session_factory, name="Adidas Shirt", brand_name="Adidas")
    await make_product(session_factory, name="Puma Shirt", brand_name="Puma")
    assert await result_names(repo, f(brand_id=[nike.brand_id, adidas.brand_id])) == {
        "Nike Shirt",
        "Adidas Shirt",
    }


async def test_filter_by_category(repo, session_factory):
    shirt = await make_product(session_factory, name="Shirt", category_name="Shirts")
    await make_product(session_factory, name="Pants", category_name="Pants")
    assert await result_names(repo, f(category_id=[shirt.product_category_id])) == {"Shirt"}


async def test_filter_by_multiple_categories_returns_any_match(repo, session_factory):
    shirt = await make_product(session_factory, name="Shirt", category_name="Shirts")
    pants = await make_product(session_factory, name="Pants", category_name="Pants")
    await make_product(session_factory, name="Hat", category_name="Hats")
    assert await result_names(
        repo, f(category_id=[shirt.product_category_id, pants.product_category_id])
    ) == {"Shirt", "Pants"}


async def test_filter_by_color(repo, session_factory):
    await make_product(session_factory, name="Red Shirt", color_name="red")
    await make_product(session_factory, name="Blue Shirt", color_name="blue")
    assert await result_names(repo, f(color=["red"])) == {"Red Shirt"}


async def test_filter_by_multiple_colors_returns_any_match(repo, session_factory):
    await make_product(session_factory, name="Red", color_name="red")
    await make_product(session_factory, name="Blue", color_name="blue")
    await make_product(session_factory, name="Green", color_name="green")
    assert await result_names(repo, f(color=["red", "blue"])) == {"Red", "Blue"}


async def test_filter_by_size(repo, session_factory):
    await make_product(session_factory, name="Small Shirt", size_name="S")
    await make_product(session_factory, name="Large Shirt", size_name="L")
    assert await result_names(repo, f(size=["S"])) == {"Small Shirt"}


async def test_filter_by_multiple_sizes_returns_any_match(repo, session_factory):
    await make_product(session_factory, name="Small", size_name="S")
    await make_product(session_factory, name="Medium", size_name="M")
    await make_product(session_factory, name="Large", size_name="L")
    assert await result_names(repo, f(size=["S", "M"])) == {"Small", "Medium"}


async def test_filter_by_min_price(repo, session_factory):
    await make_product(session_factory, name="Cheap", sale_price=500)
    await make_product(session_factory, name="Expensive", sale_price=5000)
    assert await result_names(repo, f(min_price=1000)) == {"Expensive"}


async def test_filter_by_max_price(repo, session_factory):
    await make_product(session_factory, name="Cheap", sale_price=500)
    await make_product(session_factory, name="Expensive", sale_price=5000)
    assert await result_names(repo, f(max_price=1000)) == {"Cheap"}


async def test_filter_by_price_range(repo, session_factory):
    await make_product(session_factory, name="Very Cheap", sale_price=200)
    await make_product(session_factory, name="Mid Range", sale_price=2000)
    await make_product(session_factory, name="Expensive", sale_price=8000)
    assert await result_names(repo, f(min_price=1000, max_price=5000)) == {"Mid Range"}


async def test_filter_in_stock_excludes_out_of_stock(repo, session_factory):
    await make_product(session_factory, name="Available", in_stock=1)
    await make_product(session_factory, name="Sold Out", in_stock=0)
    assert await result_names(repo, f(in_stock=True)) == {"Available"}


async def test_no_in_stock_filter_returns_all(repo, session_factory):
    await make_product(session_factory, name="Available", in_stock=1)
    await make_product(session_factory, name="Sold Out", in_stock=0)
    _, total = await repo.search(f(), limit=100, offset=0)
    assert total == 2


async def test_explicit_false_in_stock_filter_returns_all(repo, session_factory):
    await make_product(session_factory, name="Available", in_stock=1)
    await make_product(session_factory, name="Sold Out", in_stock=0)
    _, total = await repo.search(f(in_stock=False), limit=100, offset=0)
    assert total == 2


async def test_filter_by_min_rating(repo, session_factory):
    great = await make_product(session_factory, name="Great")
    ok = await make_product(session_factory, name="OK")
    await make_product(session_factory, name="No Reviews")
    assert great.id is not None and ok.id is not None
    await add_review(session_factory, great.id, rating=5)
    await add_review(session_factory, ok.id, rating=3)
    assert await result_names(repo, f(min_rating=4.0)) == {"Great"}


async def test_filter_discount_shows_only_discounted(repo, session_factory):
    await make_product(session_factory, name="On Sale", original_price=5000, sale_price=3000)
    await make_product(session_factory, name="Full Price")
    assert await result_names(repo, f(discount=True)) == {"On Sale"}


async def test_no_discount_filter_returns_all(repo, session_factory):
    await make_product(session_factory, name="On Sale", original_price=5000, sale_price=3000)
    await make_product(session_factory, name="Full Price")
    _, total = await repo.search(f(), limit=100, offset=0)
    assert total == 2


async def test_filter_by_tag(repo, session_factory):
    summer = await make_product(session_factory, name="Summer Dress")
    await make_product(session_factory, name="Winter Coat")
    assert summer.id is not None
    await add_tag(session_factory, summer.id, "summer")
    assert await result_names(repo, f(tag=["summer"])) == {"Summer Dress"}


async def test_filter_by_multiple_tags_returns_any_match(repo, session_factory):
    summer = await make_product(session_factory, name="Summer Dress")
    sale = await make_product(session_factory, name="Sale Jacket")
    await make_product(session_factory, name="Regular Pants")
    assert summer.id is not None and sale.id is not None
    await add_tag(session_factory, summer.id, "summer")
    await add_tag(session_factory, sale.id, "sale")
    assert await result_names(repo, f(tag=["summer", "sale"])) == {
        "Summer Dress",
        "Sale Jacket",
    }


async def test_has_review_excludes_products_without_reviews(repo, session_factory):
    reviewed = await make_product(session_factory, name="Reviewed")
    await make_product(session_factory, name="No Reviews")
    assert reviewed.id is not None
    await add_review(session_factory, reviewed.id, rating=4)
    assert await result_names(repo, f(has_review=True)) == {"Reviewed"}


async def test_no_has_review_filter_returns_all(repo, session_factory):
    reviewed = await make_product(session_factory, name="Reviewed")
    await make_product(session_factory, name="No Reviews")
    assert reviewed.id is not None
    await add_review(session_factory, reviewed.id, rating=4)
    _, total = await repo.search(f(), limit=100, offset=0)
    assert total == 2
