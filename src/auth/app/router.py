from datetime import datetime, timedelta, timezone
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from passlib.hash import pbkdf2_sha256
from sqlmodel import Session

from src.auth.app.dependencies import AccessTokenBearer, RefreshTokenBearer
from src.auth.redis import add_user_to_blocklist
from src.dependencies import get_session

from ..models import UserProfile
from ..service import UserService
from ..utils.jwt import create_jwt_token, decode_token
from .schemas import UserProfileCreate, UserProfileLogin, UserProfilePublic


def verify_password(password: str, hash: str) -> bool:
    return pbkdf2_sha256.verify(password, hash)


auth_router: APIRouter = APIRouter(
    prefix="/auth", tags=["auth"], dependencies=[Depends(get_session)]
)
user_service: UserService = UserService()

access_token_bearer = AccessTokenBearer()
refresh_token_bearer = RefreshTokenBearer()


@auth_router.post(
    "/signup", response_model=UserProfilePublic, status_code=status.HTTP_201_CREATED
)
def create_user_account(
    user_data: UserProfileCreate, session: Annotated[Session, Depends(get_session)]
) -> UserProfile:
    email: str = user_data.email

    user_exists: bool = user_service.user_exists(email, session)

    if user_exists:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User with email already exists",
        )

    new_user: UserProfile = user_service.create_user(user_data, session)

    return new_user


@auth_router.get(
    "/users", status_code=status.HTTP_200_OK, response_model=list[UserProfilePublic]
)
async def get_all_users(
    session: Annotated[Session, Depends(get_session)],
) -> list[UserProfile]:
    users: list[UserProfile] = user_service.get_all_users(session)

    return users


@auth_router.post("/login", status_code=status.HTTP_200_OK)
async def login_user(
    user_data: UserProfileLogin, session: Annotated[Session, Depends(get_session)]
) -> dict[str, str | UserProfile]:
    email: str = user_data.email
    password: str = user_data.password

    user: UserProfile | None = user_service.get_user_by_email(email, session)

    if user is not None and verify_password(password, user.hashed_password):
        _user_data = {
            "user_id": str(user.id),
            "email": user.email,
        }
        access_token: str = create_jwt_token(user_data=_user_data)
        refresh_token: str = create_jwt_token(
            user_data={**_user_data, "role": "to add"},
            refresh=True,
            expiry=timedelta(days=2),
        )

        return {
            "message": "Login Successful",
            "access_token": access_token,
            "refresh_token": refresh_token,
            "user": user,  # Probably need to change it to hide some fields?
        }

    else:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid Email Or Password"
        )


@auth_router.post("/refresh-token", status_code=status.HTTP_200_OK)
async def refresh_token(
    credentials: Annotated[Any, Depends(refresh_token_bearer)],
) -> JSONResponse:
    token_details: dict[str, Any] | None = decode_token(credentials.credentials)

    if not token_details:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token"
        )

    expiry_timestamp: str = token_details["exp"]

    if expiry_timestamp and datetime.fromtimestamp(
        timestamp=float(expiry_timestamp), tz=timezone.utc
    ) > datetime.now(timezone.utc):
        new_access_token = create_jwt_token(user_data=token_details["user"])
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"access_token": new_access_token},
        )
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token"
    )


@auth_router.post("/logout", status_code=status.HTTP_200_OK)
async def logout(
    credentials: Annotated[Any, Depends(access_token_bearer)],
) -> JSONResponse:
    """Revoke all tokens for the user (access and refresh tokens)"""
    token_details: dict[str, Any] | None = decode_token(credentials.credentials)

    if not token_details:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token"
        )

    user_id: str = token_details["user"]["user_id"]
    add_user_to_blocklist(user_id)

    return JSONResponse(
        status_code=status.HTTP_200_OK, content={"message": "Logout successful"}
    )
