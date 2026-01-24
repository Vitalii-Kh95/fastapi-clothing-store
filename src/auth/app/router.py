from typing import Annotated, Any

import jwt
from fastapi import APIRouter, Body, Depends, HTTPException, status
from fastapi.responses import JSONResponse

from src.auth.exceptions import InvalidCredentialsError
from src.dependencies import get_uow
from src.shop.service_layer.uow import SQLAlchemyUnitOfWork

from ..models import UserProfile
from ..service_layer.services import UserService
from ..utils.jwt import create_jwt_token, decode_token
from .schemas import (
    UserProfileCreate,
    UserProfileLogin,
    UserProfilePublic,
)

auth_router: APIRouter = APIRouter(prefix="/auth", tags=["auth"])
user_service: UserService = UserService(SQLAlchemyUnitOfWork())


@auth_router.post(
    "/signup", response_model=UserProfilePublic, status_code=status.HTTP_201_CREATED
)
async def create_user_account(user_data: UserProfileCreate) -> UserProfile:
    email: str = user_data.email

    user_exists: bool = await user_service.user_exists(email)

    if user_exists:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User with email already exists",
        )

    new_user: UserProfile = await user_service.create_user(user_data)

    return new_user


@auth_router.get(
    "/users", status_code=status.HTTP_200_OK, response_model=list[UserProfilePublic]
)
async def get_all_users() -> list[UserProfile]:
    users: list[UserProfile] = await user_service.get_all_users()

    return users


@auth_router.post("/login", status_code=status.HTTP_200_OK)
async def authenticate(user_data: UserProfileLogin) -> dict[str, str | UserProfile]:
    try:
        result = await user_service.authenticate(user_data.email, user_data.password)

        return {
            "message": "Login Successful",
            **vars(result),
        }

    except InvalidCredentialsError as e:
        raise HTTPException(status_code=401, detail="Invalid Email Or Password") from e


@auth_router.post("/refresh-token", status_code=status.HTTP_200_OK)
async def refresh_token(
    refresh_token: Annotated[str, Body(embed=True)],
) -> JSONResponse:
    try:
        new_access_token = await user_service.refresh_token(refresh_token)

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"access_token": new_access_token},
        )
    except jwt.PyJWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e)
        ) from e


@auth_router.post("/logout", status_code=status.HTTP_200_OK)
async def logout(access_token: Annotated[str, Body(embed=True)]) -> JSONResponse:
    """Revoke all tokens for the user (access and refresh tokens)"""
    user_service.logout_from_all_devices(access_token)

    return JSONResponse(
        status_code=status.HTTP_200_OK, content={"message": "Logout successful"}
    )
