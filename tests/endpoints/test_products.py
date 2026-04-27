from uuid import UUID, uuid4

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from src.app.products_router import get_product_service, products_router
from src.app.schemas import ProductFilters, ProductReadModel
from src.services.products import ProductService


# ── Fake repository ───────────────────────────────────────────────────────────

class FakeProductRepository:
    def __init__(self):
        self.products: list[ProductReadModel] = []

    async def search(
        self, filters: ProductFilters, limit: int, offset: int
    ) -> list[ProductReadModel]:
        results = list(self.products)

        if filters.name:
            results = [p for p in results if filters.name.lower() in p.name.lower()]
        if filters.category_id:
            results = [p for p in results if p.category_id == filters.category_id]
        if filters.brand_ids:
            results = [p for p in results if p.brand_id in filters.brand_ids]
        if filters.colors:
            results = [p for p in results if any(c in p.colors for c in filters.colors)]
        if filters.min_price is not None:
            results = [p for p in results if p.min_price >= filters.min_price]
        if filters.max_price is not None:
            results = [p for p in results if p.min_price <= filters.max_price]
        if filters.in_stock:
            results = [p for p in results if p.in_stock]
        if filters.min_rating is not None:
            results = [
                p for p in results
                if p.avg_rating is not None and p.avg_rating >= filters.min_rating
            ]

        return results[offset : offset + limit]

    async def get_by_id(self, product_id: UUID) -> ProductReadModel | None:
        return next((p for p in self.products if p.id == product_id), None)


# ── Helpers ───────────────────────────────────────────────────────────────────

def make_product(**kwargs) -> ProductReadModel:
    return ProductReadModel(
        **{
            "id": uuid4(),
            "name": "Test Product",
            "description": "A description",
            "brand_id": uuid4(),
            "brand": "Test Brand",
            "category_id": uuid4(),
            "category": "Test Category",
            "colors": ["black"],
            "sizes": ["M"],
            "min_price": 2000,
            "in_stock": True,
            "avg_rating": 4.0,
            "about": {},
            **kwargs,
        }
    )


@pytest.fixture
async def products_client():
    repo = FakeProductRepository()
    app = FastAPI()
    app.include_router(products_router)
    app.dependency_overrides[get_product_service] = lambda: ProductService(repo)

    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://x"
    ) as client:
        yield client, repo


# ── Tests: basic ─────────────────────────────────────────────────────────────

async def test_empty_list(products_client):
    client, _ = products_client
    response = await client.get("/products")
    assert response.status_code == 200
    assert response.json() == []


async def test_returns_all_products(products_client):
    client, repo = products_client
    repo.products = [make_product(name="Shirt"), make_product(name="Pants")]
    response = await client.get("/products")
    assert response.status_code == 200
    assert len(response.json()) == 2


# ── Tests: filters ────────────────────────────────────────────────────────────

async def test_filter_by_name(products_client):
    client, repo = products_client
    repo.products = [make_product(name="Blue Shirt"), make_product(name="Red Pants")]
    response = await client.get("/products?name=shirt")
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "Blue Shirt"


async def test_filter_by_name_is_case_insensitive(products_client):
    client, repo = products_client
    repo.products = [make_product(name="Blue Shirt"), make_product(name="Red Pants")]
    response = await client.get("/products?name=SHIRT")
    assert len(response.json()) == 1


async def test_filter_by_color(products_client):
    client, repo = products_client
    repo.products = [
        make_product(name="Red Shirt", colors=["red"]),
        make_product(name="Blue Shirt", colors=["blue"]),
    ]
    response = await client.get("/products?color=red")
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "Red Shirt"


async def test_filter_by_multiple_colors_returns_any_match(products_client):
    client, repo = products_client
    repo.products = [
        make_product(name="Red", colors=["red"]),
        make_product(name="Blue", colors=["blue"]),
        make_product(name="Green", colors=["green"]),
    ]
    response = await client.get("/products?color=red&color=blue")
    assert len(response.json()) == 2


async def test_filter_by_brand(products_client):
    client, repo = products_client
    nike_id = uuid4()
    repo.products = [
        make_product(name="Nike Shirt", brand_id=nike_id, brand="Nike"),
        make_product(name="Adidas Shirt", brand_id=uuid4(), brand="Adidas"),
    ]
    response = await client.get(f"/products?brand_id={nike_id}")
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "Nike Shirt"


async def test_filter_by_category(products_client):
    client, repo = products_client
    shirts_id = uuid4()
    repo.products = [
        make_product(name="Shirt", category_id=shirts_id, category="Shirts"),
        make_product(name="Pants", category_id=uuid4(), category="Pants"),
    ]
    response = await client.get(f"/products?category_id={shirts_id}")
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "Shirt"


async def test_filter_by_min_price(products_client):
    client, repo = products_client
    repo.products = [
        make_product(name="Cheap", min_price=500),
        make_product(name="Expensive", min_price=5000),
    ]
    response = await client.get("/products?min_price=1000")
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "Expensive"


async def test_filter_by_max_price(products_client):
    client, repo = products_client
    repo.products = [
        make_product(name="Cheap", min_price=500),
        make_product(name="Expensive", min_price=5000),
    ]
    response = await client.get("/products?max_price=1000")
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "Cheap"


async def test_filter_by_price_range(products_client):
    client, repo = products_client
    repo.products = [
        make_product(name="Very Cheap", min_price=200),
        make_product(name="Mid Range", min_price=2000),
        make_product(name="Expensive", min_price=8000),
    ]
    response = await client.get("/products?min_price=1000&max_price=5000")
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "Mid Range"


async def test_filter_in_stock_excludes_out_of_stock(products_client):
    client, repo = products_client
    repo.products = [
        make_product(name="Available", in_stock=True),
        make_product(name="Sold Out", in_stock=False),
    ]
    response = await client.get("/products?in_stock=true")
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "Available"


async def test_no_in_stock_filter_returns_all(products_client):
    client, repo = products_client
    repo.products = [
        make_product(name="Available", in_stock=True),
        make_product(name="Sold Out", in_stock=False),
    ]
    response = await client.get("/products")
    assert len(response.json()) == 2


async def test_filter_by_min_rating(products_client):
    client, repo = products_client
    repo.products = [
        make_product(name="Great", avg_rating=4.5),
        make_product(name="OK", avg_rating=3.0),
        make_product(name="No Reviews", avg_rating=None),
    ]
    response = await client.get("/products?min_rating=4.0")
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "Great"


# ── Tests: pagination ─────────────────────────────────────────────────────────

async def test_pagination_default_page_size(products_client):
    client, repo = products_client
    repo.products = [make_product() for _ in range(25)]
    response = await client.get("/products")
    assert len(response.json()) == 20


async def test_pagination_page_2(products_client):
    client, repo = products_client
    repo.products = [make_product(name=f"Product {i}") for i in range(25)]
    response = await client.get("/products?page=2&page_size=10")
    data = response.json()
    assert len(data) == 10
    assert data[0]["name"] == "Product 10"


async def test_pagination_last_page_partial(products_client):
    client, repo = products_client
    repo.products = [make_product() for _ in range(7)]
    response = await client.get("/products?page=2&page_size=5")
    assert len(response.json()) == 2
