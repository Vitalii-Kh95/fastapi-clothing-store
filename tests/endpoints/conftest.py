"""
Fixtures scoped to tests/endpoints/.

client
    Single HTTPX AsyncClient with all routers mounted. DB dependencies are
    wired to the test session_factory — products router via dependency_overrides,
    auth router via monkey-patching its module-level singleton (it doesn't use
    FastAPI DI for the service yet). Checkout has no DB dependency.
    Cleanup happens automatically through session_factory → _cleanup.
"""
import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from src.app.auth_router import auth_router
from src.app.checkout_router import checkout_router
from src.app.products_router import get_product_service, products_router
from src.services.products import ProductService


@pytest.fixture
async def client(session_factory):
    # auth_router uses a module-level singleton (user_service) intentionally —
    # no per-endpoint DI parameter noise. Downside: must monkey-patch for tests.
    # products_router uses get_product_service() + Depends(), so dependency_overrides
    # is enough — no global state touched.
    from src.app.auth_router import user_service

    original_sf = user_service.session_factory
    user_service.session_factory = session_factory

    app = FastAPI()
    app.include_router(auth_router)
    app.include_router(products_router)
    app.include_router(checkout_router)
    app.dependency_overrides[get_product_service] = lambda: ProductService(session_factory)

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://x") as ac:
        yield ac

    user_service.session_factory = original_sf
