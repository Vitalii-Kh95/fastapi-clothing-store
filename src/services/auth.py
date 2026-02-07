import uuid
from datetime import timedelta
from typing import TYPE_CHECKING, Any

import jwt
from passlib.hash import pbkdf2_sha256
from sqlmodel import select

from ..app.schemas import AuthResult
from ..database import DEFAULT_SESSION_FACTORY
from ..exceptions import InvalidCredentialsError, UserAlreadyExistsError
from ..models.auth import UserProfile
from ..utils.blocklist import (
    revoke_all_tokens_for_user,
    was_token_issued_before_user_logout,
)
from ..utils.jwt import UserData, create_jwt_token, decode_token
from ..utils.twilio import (
    VerificationError,
    check_verification_code,
    send_verification_code_to_client,
)

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import async_sessionmaker
    from sqlmodel.ext.asyncio.session import AsyncSession


class UserService:
    def __init__(
        self,
        session_factory: "async_sessionmaker[AsyncSession]" = DEFAULT_SESSION_FACTORY,
    ):
        self.session_factory = session_factory

    def _create_tokens(self, user_data: UserData):
        access_token: str = create_jwt_token(user_data=user_data)
        refresh_token: str = create_jwt_token(
            user_data={**user_data},
            refresh=True,
            expiry=timedelta(days=2),
        )

        return access_token, refresh_token

    async def _get_user_by_id(
        self, session: "AsyncSession", user_id: uuid.UUID
    ) -> UserProfile | None:
        stmt = select(UserProfile).where(UserProfile.id == user_id)
        result = await session.exec(stmt)
        return result.one_or_none()

    async def _get_user_by_email(
        self, session: "AsyncSession", email: str
    ) -> UserProfile | None:
        stmt = select(UserProfile).where(UserProfile.email == email)
        result = await session.exec(stmt)
        return result.one_or_none()

    async def _get_user_by_phone(
        self, session: "AsyncSession", phone_number: str
    ) -> UserProfile | None:
        stmt = select(UserProfile).where(UserProfile.phone_number == phone_number)
        result = await session.exec(stmt)
        return result.one_or_none()

    # async def create_user(self, user_data: UserProfileCreate) -> UserProfile:
    #     async with self.session_factory() as session:
    #         existing_by_phone = await self._get_user_by_phone(
    #             session, user_data.phone_number
    #         )
    #         if existing_by_phone is not None:
    #             raise UserAlreadyExistsError(
    #                 f"User with phone {user_data.phone_number} already exists"
    #             )

    #         if user_data.email:
    #             existing_by_email = await self._get_user_by_email(
    #                 session, user_data.email
    #             )
    #             if existing_by_email is not None:
    #                 raise UserAlreadyExistsError(
    #                     f"User with email {user_data.email} already exists"
    #                 )

    #         user_data_dict = user_data.model_dump()
    #         new_user = UserProfile(**user_data_dict)
    #         new_user.hashed_password = _generate_passwd_hash(user_data_dict["password"])

    #         session.add(new_user)
    #         await session.commit()
    #         await session.refresh(new_user)
    #     return new_user

    def request_code(self, phone_number: str) -> None:
        send_verification_code_to_client(phone_number)

    async def verify_and_authenticate(
        self,
        phone_number: str,
        code: str,
        given_name: str,
        surname: str,
        email: str | None = None,
    ) -> AuthResult:
        if not check_verification_code(phone_number, code):
            raise InvalidCredentialsError("Invalid verification code")

        async with self.session_factory() as session:
            user = await self._get_user_by_phone(session, phone_number)
            if user is None:
                user = UserProfile(
                    phone_number=phone_number,
                    given_name=given_name,
                    surname=surname,
                    email=email,
                )
                session.add(user)
            else:
                user.given_name = given_name
                user.surname = surname
                user.email = email
            await session.commit()
            await session.refresh(user)

        access_token, refresh_token = self._create_tokens({"user_id": str(user.id)})
        return AuthResult(
            user_id=str(user.id),
            access_token=access_token,
            refresh_token=refresh_token,
        )

    async def get_me(self, access_token: str) -> UserProfile:
        token_data = decode_token(access_token)
        user_id = uuid.UUID(token_data["user"]["user_id"])
        async with self.session_factory() as session:
            user = await self._get_user_by_id(session, user_id)
        if user is None:
            raise InvalidCredentialsError("User not found")
        return user

    async def list(self) -> list[UserProfile]:
        async with self.session_factory() as session:
            stmt = select(UserProfile)
            result = await session.exec(stmt)
            return list(result.all())

    # async def authenticate(self, login_data: UserProfileLogin) -> AuthResult:
    #     async with self.session_factory() as session:
    #         user: UserProfile | None = None
    #         if login_data.email:
    #             user = await self._get_user_by_email(session, login_data.email)
    #         elif login_data.phone_number:
    #             user = await self._get_user_by_phone(session, login_data.phone_number)
    #
    #     if not user or not _verify_password(login_data.password, user.hashed_password):
    #         raise InvalidCredentialsError("Invalid credentials")
    #
    #     access_token, refresh_token = self._create_tokens({"user_id": str(user.id)})
    #
    #     return AuthResult(
    #         user_id=str(user.id),
    #         access_token=access_token,
    #         refresh_token=refresh_token,
    #     )

    # async def resolve_or_create_customer(self, user_data, session):

    async def refresh_token(self, refresh_token: str) -> str:
        try:
            token_details: dict[str, Any] | None = decode_token(
                refresh_token
            )  # decoding checks jwt format validity and make some checks
            # exp, iat and nbf will only be verified if present.

        except jwt.PyJWTError as e:
            raise jwt.InvalidTokenError("Invalid or expired token") from e

        if not token_details.get("refresh"):
            raise jwt.InvalidSignatureError("You need to provide a refresh token")

        if self.is_token_revoked(
            token_issued_at=token_details["iat"],
            user_id=token_details["user"]["user_id"],
        ):
            raise jwt.InvalidTokenError("The token was revoked")

        access_token: str = create_jwt_token(user_data=token_details["user"])

        return access_token

    def logout_from_all_devices(self, access_token: str) -> None:
        """
        Logout user from all devices by invalidating all their tokens.

        After calling this, any token issued before this moment will be rejected.
        The user will need to log in again on all devices.

        Args:
            user_id: The unique identifier of the user to logout
        """
        token_data = decode_token(access_token)
        if not token_data:
            raise jwt.InvalidTokenError()
        user_id = token_data["user"]["user_id"]
        revoke_all_tokens_for_user(user_id)

    def is_token_revoked(self, user_id: str, token_issued_at: int) -> bool:
        """
        Check if a token has been revoked due to user logging out from all devices.

        Args:
            user_id: The user who owns the token
            token_issued_at: The 'iat' claim from the JWT (Unix timestamp when token was created)

        Returns:
            True if token is revoked and should be rejected
            False if token is still valid
        """
        return was_token_issued_before_user_logout(user_id, token_issued_at)
