import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from src.app.checkout_router import checkout_router


@pytest.fixture
async def checkout_client():
    app = FastAPI()
    app.include_router(router=checkout_router)

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://x",
    ) as ac:
        yield ac


async def test_checkout_creates_stripe_session(checkout_client):
    response = await checkout_client.post("/checkout/checkout")
    assert response.status_code == 200

    data = response.json()
    assert "checkout_url" in data
    assert "session_id" in data
    assert data["checkout_url"].startswith("https://checkout.stripe.com/")
    assert data["session_id"].startswith("cs_test_")
