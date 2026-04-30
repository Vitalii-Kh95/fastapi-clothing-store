async def test_checkout_creates_stripe_session(checkout_client):
    response = await checkout_client.post("/checkout/checkout")
    assert response.status_code == 200

    data = response.json()
    assert "checkout_url" in data
    assert "session_id" in data
    assert data["checkout_url"].startswith("https://checkout.stripe.com/")
    assert data["session_id"].startswith("cs_test_")
