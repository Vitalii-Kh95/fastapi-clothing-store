import pytest

from src.app.schemas import UserProfileCreate
from src.exceptions import InvalidCredentialsError


@pytest.fixture
async def registered_user(user_service):
    user_data = UserProfileCreate(
        email="test@test.com", password="password1A", given_name="John", surname="Doe"
    )
    await user_service.create_user(user_data)
    return user_data


async def test_user_can_login(user_service, registered_user):
    result = await user_service.authenticate(
        registered_user.email, registered_user.password
    )
    assert result.access_token
    assert result.refresh_token
    assert result.user_id


async def test_login_with_wrong_password_raises(user_service, registered_user):
    with pytest.raises(InvalidCredentialsError):
        await user_service.authenticate(registered_user.email, "wrongPass1A")


async def test_login_with_nonexistent_email_raises(user_service):
    with pytest.raises(InvalidCredentialsError):
        await user_service.authenticate("nobody@test.com", "password1A")


async def test_user_can_logout(user_service, registered_user, test_redis):
    result = await user_service.authenticate(
        registered_user.email, registered_user.password
    )
    user_service.logout_from_all_devices(result.access_token)

    assert user_service.is_token_revoked(
        user_id=result.user_id,
        token_issued_at=0,  # any token issued before logout should be revoked
    )


async def test_refresh_after_logout_is_rejected(
    user_service, registered_user, test_redis
):
    result = await user_service.authenticate(
        registered_user.email, registered_user.password
    )
    user_service.logout_from_all_devices(result.access_token)

    with pytest.raises(Exception):
        await user_service.refresh_token(result.refresh_token)


async def test_refresh_token_returns_new_access_token(
    user_service, registered_user, test_redis
):
    result = await user_service.authenticate(
        registered_user.email, registered_user.password
    )
    new_access_token = await user_service.refresh_token(result.refresh_token)
    assert new_access_token
    assert new_access_token != result.access_token


async def test_password_is_not_stored_as_plaintext(user_service, registered_user):
    user = await user_service.get_user_by_email(registered_user.email)
    assert user.hashed_password != registered_user.password
