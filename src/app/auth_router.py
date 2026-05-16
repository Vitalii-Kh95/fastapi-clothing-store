from re import A
from typing import Annotated

import jwt
from fastapi import APIRouter, Body, Depends, HTTPException, Response, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydanja import DANJAResource
from pydantic import BaseModel, create_model

from src.exceptions import InvalidCredentialsError

from ..services.auth import UserService
from ..utils.twilio import VerificationError
from ..utils.jsonapi import JSONAPIDocument
from .schemas import (
    AuthTokenAttributes,
    AuthTokenData,
    JsonApiResponse,
    UserProfilePublic,
    VerifyCodeIn,
)

# default_response_class sets Content-Type: application/vnd.api+json on every endpoint in this router without repeating it per method
auth_router: APIRouter = APIRouter(
    prefix="/auth", tags=["auth"], default_response_class=JsonApiResponse
)
user_service: UserService = UserService()
bearer_scheme = HTTPBearer()


def get_access_token(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(bearer_scheme)],
) -> JSONAPIDocument:
    return JSONAPIDocument(data=credentials.credentials)


class RequestCodeIn(BaseModel):
    phone_number: str


@auth_router.post("/request-code", status_code=status.HTTP_204_NO_CONTENT)
async def request_code(
    body: JSONAPIDocument[RequestCodeIn],
) -> None:
    """Send a one-time verification code to the given phone number."""
    try:
        user_service.request_code(body.data.phone_number)
    except VerificationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e


@auth_router.post("/verify-code", status_code=status.HTTP_200_OK)
async def verify_code(
    body: JSONAPIDocument[VerifyCodeIn],
) -> JSONAPIDocument[AuthTokenData]:
    """Verify the OTP code and return access and refresh tokens."""
    try:
        result = await user_service.verify_and_authenticate(
            phone_number=body.data.phone_number,
            code=body.data.code,
            full_name=body.data.full_name,
            email=body.data.email,
        )
        return JSONAPIDocument(
            data=AuthTokenData(
                id=result.user_id,
                attributes=AuthTokenAttributes(
                    access_token=result.access_token,
                    refresh_token=result.refresh_token,
                ),
            )
        )
    except InvalidCredentialsError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e)
        ) from e


@auth_router.get(
    "/users",
    status_code=status.HTTP_200_OK,
    response_model=JSONAPIDocument[list[UserProfilePublic]],
)
async def get_all_users():
    """Return all registered users."""
    return JSONAPIDocument(data=await user_service.list())


@auth_router.get(
    "/me",
    status_code=status.HTTP_200_OK,
    response_model=JSONAPIDocument[UserProfilePublic],
)
async def get_me(
    access_token: Annotated[str, Depends(get_access_token)],
):
    """Return the profile of the currently authenticated user."""
    try:
        user = await user_service.get_me(access_token)
        return JSONAPIDocument(data=user)
    except (jwt.PyJWTError, InvalidCredentialsError) as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e)
        ) from e


class AccessTokenResponse(BaseModel):
    """New access token issued after a successful token refresh."""

    access_token: str


@auth_router.post("/refresh-token", status_code=status.HTTP_200_OK)
async def refresh_token(
    token: Annotated[str, Depends(get_access_token)],
) -> JSONAPIDocument[AccessTokenResponse]:
    """Issue a new access token from a valid refresh token."""
    try:
        new_access_token = await user_service.refresh_token(token)
        return JSONAPIDocument(data=AccessTokenResponse(access_token=new_access_token))
    except jwt.PyJWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e)
        ) from e


@auth_router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    access_token: Annotated[str, Depends(get_access_token)],
) -> None:
    """Invalidate all tokens for the current user."""
    try:
        user_service.logout_from_all_devices(access_token)
    except jwt.PyJWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e)
        ) from e
