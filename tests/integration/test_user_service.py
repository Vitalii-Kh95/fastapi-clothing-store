'''
It's just repeating the code from e2e and the tests in there don't hold any value. I just checked if session_factory fixture works and "test_data_does_not_persist_across_tests"'''

import pytest

from src.app.schemas import UserProfileCreate
from src.exceptions import UserAlreadyExistsError


async def test_create_user(user_service):
    user_data = UserProfileCreate(
        email="a@b.com", password="password1A", given_name="John", surname="Doe"
    )
    user = await user_service.create_user(user_data)
    assert user.email == user_data.email
    assert user.given_name == user_data.given_name
    assert user.id is not None


async def test_create_duplicate_user_raises(user_service):
    user_data = UserProfileCreate(
        email="dup@test.com", password="password1A", given_name="Jane", surname="Doe"
    )
    await user_service.create_user(user_data)

    with pytest.raises(UserAlreadyExistsError):
        await user_service.create_user(user_data)


async def test_list_returns_created_users(user_service):
    await user_service.create_user(
        UserProfileCreate(
            email="one@test.com", password="password1A", given_name="A", surname="B"
        )
    )
    await user_service.create_user(
        UserProfileCreate(
            email="two@test.com", password="password1A", given_name="C", surname="D"
        )
    )
    users = await user_service.list()
    assert len(users) == 2
    emails = {u.email for u in users}
    assert emails == {"one@test.com", "two@test.com"}


async def test_data_does_not_persist_across_tests(user_service):
    """Verify cleanup works — no leftover data from previous tests."""
    users = await user_service.list()
    assert users == []
