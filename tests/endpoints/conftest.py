"""
Fixtures scoped to tests/endpoints/.

products_client
    HTTPX AsyncClient wired to the products router with ProductService's
    dependency override injected. Yields (client, session_factory) so tests
    can seed the DB directly while also hitting the HTTP layer.
    DB cleanup happens automatically because session_factory depends on _cleanup.

checkout_client
    HTTPX AsyncClient wired to the checkout router. No DB dependency —
    checkout currently delegates to an external payment provider.
"""
import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from src.app.checkout_router import checkout_router
from src.app.products_router import get_product_service, products_router
from src.services.products import ProductService


@pytest.fixture
async def products_client(session_factory):
    app = FastAPI()
    app.include_router(products_router)
    app.dependency_overrides[get_product_service] = lambda: ProductService(session_factory)

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://x") as client:
        yield client, session_factory


@pytest.fixture
async def checkout_client():
    app = FastAPI()
    app.include_router(router=checkout_router)

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://x") as ac:
        yield ac
