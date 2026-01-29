from typing import Annotated, Any

import jwt
from fastapi import APIRouter, Body, Depends, HTTPException, status
from fastapi.responses import JSONResponse

from src.exceptions import InvalidCredentialsError, UserAlreadyExistsError

from ..models.auth import UserProfile
from ..services.auth import UserService
from ..utils.jwt import create_jwt_token, decode_token
from .schemas import (
    UserProfileCreate,
    UserProfileLogin,
    UserProfilePublic,
)

auth_router: APIRouter = APIRouter(prefix="/auth", tags=["auth"])
user_service: UserService = UserService()


@auth_router.post(
    "/signup", response_model=UserProfilePublic, status_code=status.HTTP_201_CREATED
)
async def create_user_account(user_data: UserProfileCreate) -> UserProfile:
    try:
        new_user = await user_service.create_user(user_data)
        return new_user
    except UserAlreadyExistsError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e),
        ) from e


@auth_router.get(
    "/users", status_code=status.HTTP_200_OK, response_model=list[UserProfilePublic]
)
async def get_all_users() -> list[UserProfile]:
    users = await user_service.list()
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
    try:
        user_service.logout_from_all_devices(access_token)

        return JSONResponse(
            status_code=status.HTTP_200_OK, content={"message": "Logout successful"}
        )
    except jwt.PyJWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e)
        ) from e
