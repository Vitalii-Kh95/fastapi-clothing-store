import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, TypedDict

import jwt

from src.settings import settings

ACCESS_TOKEN_EXPIRY = 3600


class UserData(TypedDict):
    user_id: str
    email: str


def create_jwt_token(
    user_data: UserData,
    expiry: timedelta = timedelta(seconds=ACCESS_TOKEN_EXPIRY),
    refresh: bool = False,
) -> str:
    payload: dict[str, Any] = {}
    payload["user"] = user_data
    payload["exp"] = datetime.now(timezone.utc) + expiry
    payload["iat"] = datetime.now(timezone.utc)
    payload["jti"] = str(uuid.uuid4())
    payload["refresh"] = refresh
    token: str = jwt.encode(
        payload=payload, key=settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM
    )
    return token


def decode_token(token: str) -> dict[str, Any]:
    token_data = jwt.decode(
        jwt=token, key=settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM]
    )
    return token_data
