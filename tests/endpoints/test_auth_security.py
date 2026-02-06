"""E2E tests — HTTP-level attack resilience."""


async def test_sql_injection_in_login_email(client):
    """SQL injection string passes Pydantic (it's a valid string) — must not leak data or crash."""
    await client.post(
        "/auth/signup",
        json={
            "email": "real@test.com",
            "phone_number": "+380501111111",
            "password": "password1A",
            "given_name": "A",
            "surname": "B",
        },
    )

    response = await client.post(
        "/auth/login",
        json={"email": "' OR 1=1;--", "password": "password1A"},
    )
    assert response.status_code == 401
