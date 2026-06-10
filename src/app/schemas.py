import re
import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import Generic, Literal, TypeVar
from uuid import UUID

from fastapi import Query, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator
from sqlmodel import SQLModel


# -------------------- Auth ---------------
@dataclass
class AuthResult:
    """Returned by the auth service after successful phone verification. Carries tokens and user id back to the router, which forwards them to the client."""

    user_id: str
    access_token: str
    refresh_token: str


# Shared sentinel — Query() in argument defaults triggers B008; module-level singleton avoids it.
_MULTI = Query(default=[])


class ProductFilters:
    """FastAPI dependency that collects all product list query params in one object. Passed through the service layer to the repository, which builds SQL filters from it."""

    def __init__(
        self,
        name: str | None = None,
        category_id: list[UUID] = _MULTI,
        gender: str | None = None,
        color: list[str] = _MULTI,
        size: list[str] = _MULTI,
        brand_id: list[UUID] = _MULTI,
        min_price: int | None = None,
        max_price: int | None = None,
        in_stock: bool | None = None,
        min_rating: float | None = None,
        tag: list[str] = _MULTI,
        discount: bool | None = None,
        has_review: bool | None = None,
    ):
        self.name = name
        self.category_ids = category_id
        self.gender = gender
        self.colors = color
        self.sizes = size
        self.brand_ids = brand_id
        self.min_price = min_price
        self.max_price = max_price
        self.in_stock = in_stock
        self.min_rating = min_rating
        self.tags = tag
        self.discount = discount
        self.has_review = has_review


class PaginationParams:
    """FastAPI dependency for page/page_size query params. Defaults to page 1, 20 items per page."""

    def __init__(
        self,
        page: int = Query(default=1, alias="page[number]"),
        page_size: int = Query(default=20, alias="page[size]"),
    ):
        self.page = page
        self.page_size = page_size


class FilterCategory(BaseModel):
    """One category entry in the filter config, with its valid sizes."""

    id: UUID
    name: str
    size_category_id: UUID
    sizes: list[str]


class FilterConfig(BaseModel):
    """Filter config returned by /filter-config. Grouped by category."""

    categories: list[FilterCategory]


class ProductAttributes(BaseModel):
    """Full product details as returned by GET /products/{id}. Contains all info needed for the product details page, including all images and available sizes/colors."""

    slug: str
    name: str
    description: str
    thumbnail: str | None
    min_price: int
    original_price: int | None
    avg_rating: float | None
    category_id: UUID
    brand_id: UUID
    available_colors: list[str]
    available_sizes: list[str]
    images: list[str]


class ProductCardAttributes(BaseModel):
    """Product as returned by the list endpoint. Contains only what a product card needs — slug for navigation, one thumbnail, prices for display, rating."""

    slug: str
    name: str
    thumbnail: str | None
    min_price: int
    original_price: int | None
    avg_rating: float | None


class ProductCardAttributesPlusId(ProductCardAttributes):  # extends with id
    id: UUID


class AuthTokenAttributes(BaseModel):
    """Token attribute payload within a JSON:API auth-tokens resource."""

    access_token: str
    refresh_token: str


class AuthTokenData(BaseModel):
    """JSON:API resource object for auth tokens."""

    type: Literal["auth-tokens"] = "auth-tokens"
    id: str
    attributes: AuthTokenAttributes


class JsonApiErrorObject(BaseModel):
    """Single error object inside a JSON:API error document."""

    status: str
    title: str
    detail: str | None = None


# class ProblemDetail(BaseModel):
#     """RFC 7807 Problem Details — standard error response body."""

#     type: str = "about:blank"
#     title: str
#     status: int
#     detail: str
#     instance: str | None = None


class JsonApiResponse(JSONResponse):
    """Default response class for all JSON:API endpoints. Sets Content-Type to application/vnd.api+json."""

    media_type = "application/vnd.api+json"


class HealthResponse(BaseModel):
    """IETF Health Check response (draft-inadarei-api-health-check). Status is pass, fail, or warn."""

    status: Literal["pass", "fail", "warn"]


class AuthTokenResponse(BaseModel):
    """Tokens issued after successful phone verification."""

    user_id: str
    access_token: str
    refresh_token: str


class VerifyCodeIn(SQLModel):
    """Request body for /verify-code. Submits the OTP code along with the user's details to complete phone-based sign-up/login."""

    phone_number: str
    code: str
    full_name: str
    email: EmailStr | None = None


class UserProfileBase(SQLModel):
    """Shared base for user profile schemas. Also inherited directly by the UserProfile ORM model."""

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
    """PATCH payload for updating a user profile. All fields optional — only provided fields are applied."""

    full_name: str | None = None
    email: EmailStr | None = None
    phone_number: str | None = None
    password: str | None = None


class UserProfilePublic(UserProfileBase):
    """User profile as returned to the client. Used as response model on GET /users and GET /me."""

    email: EmailStr | None
    phone_number: str
    sign_up_date: datetime


class UserPhoneBase(SQLModel):
    """Shared base for user phone schemas. Also inherited directly by the UserPhone ORM model."""

    phone_number: str
    is_primary: bool
    verified_at: datetime


class UserPhoneCreate(UserPhoneBase):
    """Request body for adding a phone number to a user account."""

    pass


class UserPhoneUpdate(SQLModel):
    """PATCH payload for updating a phone record. All fields optional."""

    phone_number: str | None = None
    is_primary: bool | None = None


class UserPhonePublic(UserPhoneBase):
    """Phone record as returned to the client."""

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


class ProductReviewBase(SQLModel):
    """Shared base for product review schemas. Also inherited directly by the ProductReview ORM model."""

    rating: int
    text: str


class ProductReviewUpdate(SQLModel):
    """PATCH payload for editing a review. All fields optional."""

    rating: int | None = None
    text: str | None = None


class ProductReviewCreate(ProductReviewBase):
    """Request body for submitting a new product review. Includes FK references to the reviewer and product."""

    user_profile_id: uuid.UUID
    product_id: uuid.UUID


class ProductReviewPublic(ProductReviewBase):
    """Product review as returned to the client."""

    id: uuid.UUID
    created_at: datetime
    is_verified: bool
    user_profile_id: uuid.UUID
    product_id: uuid.UUID
