from datetime import datetime, timedelta
from typing import Any

import jwt
from passlib.hash import pbkdf2_sha256
from sqlmodel import Session, desc, select

from src.shop.service_layer.uow import AbstractUnitOfWork

from ..app.schemas import AuthResult, UserProfileCreate
from ..exceptions import InvalidCredentialsError
from ..models import UserProfile
from ..utils.blocklist import (
    revoke_all_tokens_for_user,
    was_token_issued_before_user_logout,
)
from ..utils.jwt import UserData, create_jwt_token, decode_token


def verify_password(password: str, hash: str) -> bool:
    return pbkdf2_sha256.verify(password, hash)


class UserService:
    def __init__(self, uow: AbstractUnitOfWork):
        self.uow: AbstractUnitOfWork = uow

    def _create_tokens(self, user_data: UserData):
        access_token: str = create_jwt_token(user_data=user_data)
        refresh_token: str = create_jwt_token(
            user_data={**user_data},
            refresh=True,
            expiry=timedelta(days=2),
        )

        return access_token, refresh_token

    async def get_user_by_email(self, email: str) -> UserProfile | None:
        async with self.uow as uow:
            return await uow.users.get_by_email(email)

    async def user_exists(self, email: str) -> bool:
        async with self.uow as uow:
            user = await uow.users.get_by_email(email)
            return user is not None

    async def create_user(self, user_data: UserProfileCreate) -> UserProfile:
        async with self.uow as uow:
            return await uow.users.add(user_data)

    async def get_all_users(self) -> list[UserProfile]:
        async with self.uow as uow:
            return await uow.users.list()

    async def authenticate(self, email: str, password: str) -> AuthResult:
        user: UserProfile | None = await self.get_user_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            raise InvalidCredentialsError()

        access_token, refresh_token = self._create_tokens(
            {
                "user_id": str(user.id),
                "email": user.email,
            }
        )

        return AuthResult(
            user_id=str(user.id),
            access_token=access_token,
            refresh_token=refresh_token,
        )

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
