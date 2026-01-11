from fastapi import Depends, APIRouter, HTTPException, status
from .models import (
    UserProfile,
    UserProfileCreate,
    UserProfilePublic,
    UserProfileUpdate,
)
from .service import UserService
from typing import List, Annotated
from sqlmodel import Session
from datetime import timedelta
from dependencies import get_session


auth_router: APIRouter = APIRouter(
    prefix="/users", tags=["users"], dependencies=[Depends(get_session)]
)
user_service = UserService()


@auth_router.post(
    "/signup", response_model=UserProfilePublic, status_code=status.HTTP_201_CREATED
)
def create_user_Account(
    user_data: UserCreateModel, session: Annotated[Session, Depends(get_session)]
):
    email: str = user_data.email

    user_exists = user_service.user_exists(email, session)

    if user_exists:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User with email already exists",
        )

    new_user = user_service.create_user(user_data, session)

    return new_user


@auth_router.get(
    "/users", status_code=status.HTTP_200_OK, response_model=List[UserProfilePublic]
)
async def get_all_users(session: Annotated[Session, Depends(get_session)]):
    users = user_service.get_all_users(session)

    return users


@auth_router.post("/login", status_code=status.HTTP_200_OK)
async def login_user(
    user_data: UserLoginModel, session: Annotated[Session, Depends(get_session)]
):
    email = user_data.email
    password = user_data.password

    user = await user_service.get_user_by_email(email, session)

    if user is not None and check_password(password, user.password_hash):
        access_token = create_access_token({"user_id": str(user.uid)})
        refresh_token = create_access_token(
            {"user_id": str(user.uid), "refresh": True},
            expires=timedelta(days=2),
        )

        return {
            "message": "Login Successful",
            "access_token": access_token,
            "refresh_token": refresh_token,
            "user": user,
        }

    else:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid Email Or Password"
        )


@auth_router.post("/refresh_token", status_code=status.HTTP_200_OK)
async def refresh_token():
    pass


@auth_router.post("/logout", status_code=status.HTTP_200_OK)
async def logout_users():
    pass
