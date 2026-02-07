from typing import Annotated, Any

import jwt
from fastapi import APIRouter, Body, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from src.exceptions import InvalidCredentialsError

from ..models.auth import UserProfile
from ..services.auth import UserService
from ..utils.twilio import VerificationError
from .schemas import (
    UserProfilePublic,
    VerifyCodeIn,
)

auth_router: APIRouter = APIRouter(prefix="/auth", tags=["auth"])
user_service: UserService = UserService()
bearer_scheme = HTTPBearer()


def get_access_token(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(bearer_scheme)],
) -> str:
    return credentials.credentials


@auth_router.post("/request-code", status_code=status.HTTP_200_OK)
async def request_code(
    phone_number: Annotated[str, Body(embed=True)],
) -> dict[str, str]:
    try:
        user_service.request_code(phone_number)
        return {"message": "Verification code sent"}
    except VerificationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e


@auth_router.post("/verify-code", status_code=status.HTTP_200_OK)
async def verify_code(body: VerifyCodeIn) -> dict[str, str]:
    try:
        result = await user_service.verify_and_authenticate(
            phone_number=body.phone_number,
            code=body.code,
            given_name=body.given_name,
            surname=body.surname,
            email=body.email,
        )
        return {
            "message": "Login Successful",
            **vars(result),
        }
    except InvalidCredentialsError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e)
        ) from e


# @auth_router.post(
#     "/signup", response_model=UserProfilePublic, status_code=status.HTTP_201_CREATED
# )
# async def create_user_account(user_data: UserProfileCreate) -> UserProfile:
#     try:
#         new_user = await user_service.create_user(user_data)
#         return new_user
#     except UserAlreadyExistsError as e:
#         raise HTTPException(
#             status_code=status.HTTP_403_FORBIDDEN,
#             detail=str(e),
#         ) from e


@auth_router.get(
    "/users", status_code=status.HTTP_200_OK, response_model=list[UserProfilePublic]
)
async def get_all_users() -> list[UserProfile]:
    users = await user_service.list()
    return users


# @auth_router.post("/login", status_code=status.HTTP_200_OK)
# async def authenticate(login_data: UserProfileLogin) -> dict[str, str | UserProfile]:
#     try:
#         result = await user_service.authenticate(login_data)
#
#         return {
#             "message": "Login Successful",
#             **vars(result),
#         }
#
#     except InvalidCredentialsError as e:
#         raise HTTPException(status_code=401, detail="Invalid credentials") from e


@auth_router.get("/me", status_code=status.HTTP_200_OK, response_model=UserProfilePublic)
async def get_me(
    access_token: Annotated[str, Depends(get_access_token)],
) -> UserProfile:
    try:
        return await user_service.get_me(access_token)
    except (jwt.PyJWTError, InvalidCredentialsError) as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e)
        ) from e


@auth_router.post("/refresh-token", status_code=status.HTTP_200_OK)
async def refresh_token(
    token: Annotated[str, Depends(get_access_token)],
) -> JSONResponse:
    try:
        new_access_token = await user_service.refresh_token(token)

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"access_token": new_access_token},
        )
    except jwt.PyJWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e)
        ) from e


@auth_router.post("/logout", status_code=status.HTTP_200_OK)
async def logout(
    access_token: Annotated[str, Depends(get_access_token)],
) -> JSONResponse:
    try:
        user_service.logout_from_all_devices(access_token)

        return JSONResponse(
            status_code=status.HTTP_200_OK, content={"message": "Logout successful"}
        )
    except jwt.PyJWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e)
        ) from e
