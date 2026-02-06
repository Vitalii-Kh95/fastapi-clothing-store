import re
import uuid
from dataclasses import dataclass
from datetime import datetime

from pydantic import EmailStr, Field, field_validator
from sqlmodel import SQLModel

from src.domain import order


# -------------------- Auth ---------------
@dataclass
class AuthResult:
    user_id: str
    access_token: str
    refresh_token: str


# UserProfile
class UserProfileBase(SQLModel):
    given_name: str
    surname: str
    email: EmailStr


class UserProfileLogin(SQLModel):
    email: str
    password: str


class UserProfileCreate(UserProfileBase):
    password: str = Field(min_length=8, max_length=64)

    @field_validator("password")
    @classmethod
    def password_complexity(cls, v: str) -> str:
        # Custom logic: at least one digit and one uppercase
        if not re.search(r"\d", v):
            raise ValueError("Password must contain at least one digit")
        if not re.search(r"[A-Z]", v):
            raise ValueError("Password must contain at least one uppercase letter")
        return v


class UserProfileUpdate(SQLModel):
    given_name: str | None = None
    surname: str | None = None
    email: str | None = None
    password: str | None = None


class UserProfilePublic(UserProfileBase):
    id: uuid.UUID
    sign_up_date: datetime
    hashed_password: str


# UserPhone
class UserPhoneBase(SQLModel):
    phone_number: str
    is_primary: bool
    verified_at: datetime


class UserPhoneCreate(UserPhoneBase):
    pass


class UserPhoneUpdate(SQLModel):
    phone_number: str | None = None
    is_primary: bool | None = None


class UserPhonePublic(UserPhoneBase):
    id: uuid.UUID
    created_at: datetime


# ---------- Order -----
class OrderLine:
    product_item_id: str
    quantity: int
    price: int  # price to verify the price didn't change


class Cart:
    order_lines: list[OrderLine]


# ---------- Other -----
class ProductReviewBase(SQLModel):
    rating: int
    text: str


class ProductReviewUpdate(SQLModel):
    rating: int | None = None
    text: str | None = None


class ProductReviewCreate(ProductReviewBase):
    user_profile_id: uuid.UUID
    product_id: uuid.UUID


class ProductReviewPublic(ProductReviewBase):
    id: uuid.UUID
    created_at: datetime
    user_profile_id: uuid.UUID
    product_id: uuid.UUID
