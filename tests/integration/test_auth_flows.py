"""
Integration tests for UserService.

Tests call service methods directly — no HTTP layer — to verify the auth
business logic in isolation. Twilio calls are patched: we test our code's
response to valid/invalid verification outcomes, not the SMS provider itself.

Redis-dependent tests (logout, token revocation) use the test_redis fixture,
which swaps in db=1 and flushes it after each test.
"""
from unittest.mock import patch

import jwt
import pytest

from src.exceptions import InvalidCredentialsError
from src.utils.jwt import decode_token

PHONE = "+380501111111"
NAME = "John Doe"
EMAIL = "john@example.com"

valid_code = patch("src.services.auth.check_verification_code", return_value=True)
invalid_code = patch("src.services.auth.check_verification_code", return_value=False)


# ── verify_and_authenticate ────────────────────────────────────────────────────


async def test_invalid_code_raises(user_service):
    with invalid_code:
        with pytest.raises(InvalidCredentialsError):
            await user_service.verify_and_authenticate(PHONE, "wrong", NAME)


async def test_creates_new_user_on_first_login(user_service):
    with valid_code:
        result = await user_service.verify_and_authenticate(PHONE, "123456", NAME, EMAIL)

    assert result.user_id
    assert result.access_token
    assert result.refresh_token

    users = await user_service.list()
    assert len(users) == 1
    assert users[0].phone_number == PHONE
    assert users[0].full_name == NAME
    assert users[0].email == EMAIL


async def test_updates_existing_user_on_second_login(user_service):
    with valid_code:
        await user_service.verify_and_authenticate(PHONE, "123456", "Old Name")
        await user_service.verify_and_authenticate(PHONE, "123456", "New Name", EMAIL)

    users = await user_service.list()
    assert len(users) == 1
    assert users[0].full_name == "New Name"
    assert users[0].email == EMAIL


# ── get_me ─────────────────────────────────────────────────────────────────────


async def test_get_me_returns_correct_user(user_service):
    with valid_code:
        auth = await user_service.verify_and_authenticate(PHONE, "123456", NAME)

    user = await user_service.get_me(auth.access_token)
    assert str(user.id) == auth.user_id
    assert user.phone_number == PHONE


async def test_get_me_rejects_invalid_token(user_service):
    with pytest.raises(jwt.PyJWTError):
        await user_service.get_me("not.a.token")


# ── list ────────────────────────────────────────────────────────────────────────


async def test_list_empty_by_default(user_service):
    assert await user_service.list() == []


async def test_list_returns_all_users(user_service):
    with valid_code:
        await user_service.verify_and_authenticate("+380501111111", "123456", "User One")
        await user_service.verify_and_authenticate("+380502222222", "123456", "User Two")

    assert len(await user_service.list()) == 2


# ── refresh_token ───────────────────────────────────────────────────────────────


async def test_refresh_token_issues_new_access_token(user_service):
    with valid_code:
        auth = await user_service.verify_and_authenticate(PHONE, "123456", NAME)

    new_token = await user_service.refresh_token(auth.refresh_token)
    assert decode_token(new_token)["refresh"] is False


async def test_refresh_token_rejects_access_token(user_service):
    with valid_code:
        auth = await user_service.verify_and_authenticate(PHONE, "123456", NAME)

    with pytest.raises(jwt.InvalidSignatureError):
        await user_service.refresh_token(auth.access_token)


# ── logout ──────────────────────────────────────────────────────────────────────


@pytest.mark.usefixtures("test_redis")
async def test_token_valid_before_logout(user_service):
    with valid_code:
        auth = await user_service.verify_and_authenticate(PHONE, "123456", NAME)

    iat = decode_token(auth.access_token)["iat"]
    assert not user_service.is_token_revoked(user_id=auth.user_id, token_issued_at=iat)


@pytest.mark.usefixtures("test_redis")
async def test_token_revoked_after_logout(user_service):
    with valid_code:
        auth = await user_service.verify_and_authenticate(PHONE, "123456", NAME)

    user_service.logout_from_all_devices(auth.access_token)

    iat = decode_token(auth.access_token)["iat"]
    assert user_service.is_token_revoked(user_id=auth.user_id, token_issued_at=iat)
