import re
import uuid
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from fastapi import Query
from pydantic import BaseModel, EmailStr, Field, field_validator
from sqlmodel import SQLModel


# -------------------- Auth ---------------
@dataclass
class AuthResult:
    user_id: str
    access_token: str
    refresh_token: str


class ProductFilters:
    def __init__(
        self,
        name: str | None = None,
        category_id: UUID | None = None,
        gender: str | None = None,
        color: list[str] = Query(default=[]),
        size: list[str] = Query(default=[]),
        brand_id: list[UUID] = Query(default=[]),
        min_price: int | None = None,
        max_price: int | None = None,
        in_stock: bool | None = None,
        min_rating: float | None = None,
        tags: list[str] = Query(default=[]),
        discount: bool | None = None,
    ):
        self.name = name
        self.category_id = category_id
        self.gender = gender
        self.colors = color
        self.sizes = size
        self.brand_ids = brand_id
        self.min_price = min_price
        self.max_price = max_price
        self.in_stock = in_stock
        self.min_rating = min_rating
        self.tags = tags
        self.discount = discount


class PaginationParams:
    def __init__(self, page: int = 1, page_size: int = 20):
        self.page = page
        self.page_size = page_size


# ── Product output schema ─────────────────────────────────────────────────────
# Returned by both SQLProductRepository and any future ES/other repo.
# Flat and denormalized — no ORM objects, no raw DB rows.
class ProductReadModel(BaseModel):
    id: UUID
    name: str
    description: str
    brand_id: UUID
    brand: str
    category_id: UUID
    category: str
    colors: list[str]
    sizes: list[str]
    min_price: int
    in_stock: int
    avg_rating: float | None
    about: dict


class VerifyCodeIn(SQLModel):
    phone_number: str
    code: str
    full_name: str
    email: EmailStr | None = None


# UserProfile
class UserProfileBase(SQLModel):
    full_name: str = ""


# class UserProfileLogin(SQLModel):
#     email: EmailStr | None = None
#     phone_number: str | None = None
#     password: str
#
#     @field_validator("phone_number")
#     @classmethod
#     def at_least_one_identifier(cls, v: str | None, info) -> str | None:
#         email = info.data.get("email")
#         if not v and not email:
#             raise ValueError("Provide either email or phone_number")
#         return v


# class UserProfileCreate(UserProfileBase):
#     email: EmailStr | None
#     phone_number: str
#     password: str = Field(min_length=8, max_length=64)
#
# NOTE TO MYSELF. DON't USE FIELD VALIDATOR IF POSSIBLE. USE PYDANTIC BUILTINS
#     @field_validator("password")
#     @classmethod
#     def password_complexity(cls, v: str) -> str:
#         # Custom logic: at least one digit and one uppercase
#         if not re.search(r"\d", v):
#             raise ValueError("Password must contain at least one digit")
#         if not re.search(r"[A-Z]", v):
#             raise ValueError("Password must contain at least one uppercase letter")
#         return v


class UserProfileUpdate(SQLModel):
    full_name: str | None = None
    email: EmailStr | None = None
    phone_number: str | None = None
    password: str | None = None


class UserProfilePublic(UserProfileBase):
    id: uuid.UUID
    email: EmailStr | None
    phone_number: str
    sign_up_date: datetime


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


# -------------------- Checkout ---------------
class CustomerInfo(SQLModel):
    """Customer identification. Phone is primary, email for receipts."""

    phone_number: str
    full_name: str
    email: EmailStr | None = None


class CartLineItem(SQLModel):
    """One line in the cart. expected_unit_price is what the customer saw (cents)."""

    product_item_id: uuid.UUID
    quantity: int = Field(ge=1)
    expected_unit_price: int = Field(ge=0)


class CartSubmission(SQLModel):
    """Submit cart for validation: customer info + cart lines."""

    customer: CustomerInfo
    lines: list[CartLineItem] = Field(min_length=1)


class CartValidationResult(SQLModel):
    """Response from cart submission."""

    order_id: uuid.UUID
    status: str  # "cart_approved" or "rejected"
    total: int  # verified total in cents
    lines: list[CartLineItem]
    issues: list[str]  # empty if approved


class OrderStatusResponse(SQLModel):
    """Generic order status response."""

    order_id: uuid.UUID
    status: str
    total: int
    created_at: datetime
    lines: list[CartLineItem]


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
