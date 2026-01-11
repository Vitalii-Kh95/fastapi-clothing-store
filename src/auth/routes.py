from datetime import timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session

from src.dependencies import get_session

from .models import (
    UserProfile,
    UserProfileCreate,
    UserProfileLogin,
    UserProfilePublic,
)
from .service import UserService
from .utils import create_jwt_token, decode_token, verify_password  # noqa

auth_router: APIRouter = APIRouter(
    prefix="/users", tags=["users"], dependencies=[Depends(get_session)]
)
user_service: UserService = UserService()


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
    print(str(user))
    if user is not None and verify_password(password, user.hashed_password):
        print("VERIFICATION WAS A SUCCESS")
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


@auth_router.post("/refresh_token", status_code=status.HTTP_200_OK)
async def refresh_token() -> None:
    pass


@auth_router.post("/logout", status_code=status.HTTP_200_OK)
async def logout_users() -> None:
    pass
