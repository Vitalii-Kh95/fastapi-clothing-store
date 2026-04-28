# I switched to creating user using phone number
# import pytest

# from src.app.schemas import UserProfileCreate, UserProfileLogin
# from src.exceptions import InvalidCredentialsError, UserAlreadyExistsError


# @pytest.fixture
# async def registered_user(user_service):
#     user_data = UserProfileCreate(
#         email="test@test.com",
#         phone_number="+380501111111",
#         password="password1A",
#         full_name="John Doe",
#     )
#     await user_service.create_user(user_data)
#     return user_data


# async def test_create_user(user_service):
#     user_data = UserProfileCreate(
#         email="a@b.com",
#         phone_number="+380501111111",
#         password="password1A",
#         full_name="John Doe",
#     )
#     user = await user_service.create_user(user_data)
#     assert user.email == user_data.email
#     assert user.phone_number == user_data.phone_number
#     assert user.full_name == user_data.full_name
#     assert user.id is not None


# async def test_create_duplicate_user_raises(user_service):
#     user_data = UserProfileCreate(
#         email="dup@test.com",
#         phone_number="+380502222222",
#         password="password1A",
#         full_name="Jane Doe",
#     )
#     await user_service.create_user(user_data)

#     with pytest.raises(UserAlreadyExistsError):
#         await user_service.create_user(user_data)


# async def test_user_can_login(user_service, registered_user):
#     result = await user_service.authenticate(
#         UserProfileLogin(email=registered_user.email, password=registered_user.password)
#     )
#     assert result.access_token
#     assert result.refresh_token
#     assert result.user_id


# async def test_user_can_login_with_phone(user_service, registered_user):
#     result = await user_service.authenticate(
#         UserProfileLogin(
#             phone_number=registered_user.phone_number,
#             password=registered_user.password,
#         )
#     )
#     assert result.access_token
#     assert result.user_id


# async def test_login_with_wrong_password_raises(user_service, registered_user):
#     with pytest.raises(InvalidCredentialsError):
#         await user_service.authenticate(
#             UserProfileLogin(email=registered_user.email, password="wrongPass1A")
#         )


# async def test_login_with_nonexistent_email_raises(user_service):
#     with pytest.raises(InvalidCredentialsError):
#         await user_service.authenticate(
#             UserProfileLogin(email="nobody@test.com", password="password1A")
#         )


# async def test_login_with_nonexistent_phone_raises(user_service):
#     with pytest.raises(InvalidCredentialsError):
#         await user_service.authenticate(
#             UserProfileLogin(phone_number="+380502423921", password="password1A")
#         )


# async def test_login_with_insufficient_data_raises(user_service):
#     with pytest.raises(InvalidCredentialsError):
#         await user_service.authenticate(UserProfileLogin(password="password1A"))


# async def test_login_with_extra_data_raises(user_service, registered_user):
#     with pytest.raises(InvalidCredentialsError):
#         await user_service.authenticate(
#             UserProfileLogin(
#                 phone_number=registered_user.phone_number,
#                 email=registered_user.email,
#                 password=registered_user.password,
#             )
#         )


# async def test_user_can_logout(user_service, registered_user, test_redis):
#     result = await user_service.authenticate(
#         UserProfileLogin(email=registered_user.email, password=registered_user.password)
#     )
#     user_service.logout_from_all_devices(result.access_token)

#     assert user_service.is_token_revoked(
#         user_id=result.user_id,
#         token_issued_at=0,  # any token issued before logout should be revoked
#     )


# async def test_refresh_after_logout_is_rejected(
#     user_service, registered_user, test_redis
# ):
#     result = await user_service.authenticate(
#         UserProfileLogin(email=registered_user.email, password=registered_user.password)
#     )
#     user_service.logout_from_all_devices(result.access_token)

#     with pytest.raises(Exception):
#         await user_service.refresh_token(result.refresh_token)


# async def test_refresh_token_returns_new_access_token(
#     user_service, registered_user, test_redis
# ):
#     result = await user_service.authenticate(
#         UserProfileLogin(email=registered_user.email, password=registered_user.password)
#     )
#     new_access_token = await user_service.refresh_token(result.refresh_token)
#     assert new_access_token
#     assert new_access_token != result.access_token


# async def test_password_is_not_stored_as_plaintext(user_service, registered_user):
#     async with user_service.session_factory() as session:
#         from sqlmodel import select

#         from src.models.auth import UserProfile

#         stmt = select(UserProfile).where(UserProfile.email == registered_user.email)
#         result = await session.exec(stmt)
#         user = result.one()
#     assert user.hashed_password != registered_user.password


# async def test_list_returns_created_users(user_service):
#     await user_service.create_user(
#         UserProfileCreate(
#             email="one@test.com",
#             phone_number="+380503333333",
#             password="password1A",
#             full_name="A",
#         )
#     )
#     await user_service.create_user(
#         UserProfileCreate(
#             email="two@test.com",
#             phone_number="+380504444444",
#             password="password1A",
#             full_name="C",
#         )
#     )
#     users = await user_service.list()
#     assert len(users) == 2
#     emails = {u.email for u in users}
#     assert emails == {"one@test.com", "two@test.com"}


async def test_data_does_not_persist_across_tests(user_service):
    """Verify cleanup works — no leftover data from previous tests."""
    users = await user_service.list()
    assert users == []
