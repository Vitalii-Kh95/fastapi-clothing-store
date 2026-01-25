import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Any

from pydantic import BaseModel
from sqlmodel import JSON, Column, Field, Relationship

if TYPE_CHECKING:
    from src.auth.models import UserProfile


# Review
class ProductReviewBase(BaseModel):
    rating: int
    text: str


class ProductReviewUpdate(BaseModel):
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


# Product
class ProductBase(BaseModel):
    description: str
    name: str
    model_number: str


class ProductCreate(ProductBase):
    product_category_id: uuid.UUID
    brand_id: uuid.UUID | None = None
    about: dict[str, Any] | None = None


class ProductUpdate(BaseModel):
    description: str | None = None
    about: dict[str, Any] | None = None


class ProductPublic(ProductBase):
    id: uuid.UUID
    about: dict[str, Any]


# Brand
class BrandBase(BaseModel):
    name: str
    description: str


class BrandCreate(BrandBase): ...


class BrandUpdate(BaseModel):
    name: str | None = None
    description: str | None = None


class BrandPublic(BrandBase):
    id: uuid.UUID


# ProductCategory
class ProductCategoryBase(BaseModel):
    category_name: str
    category_image: str
    category_description: str


class ProductCategoryUpdate(BaseModel):
    category_name: str | None = None
    category_image: str | None = None
    category_description: str | None = None
    size_category_id: uuid.UUID | None = None
    parent_category_id: uuid.UUID | None = None


class ProductCategoryCreate(ProductCategoryBase):
    size_category_id: uuid.UUID
    parent_category_id: uuid.UUID | None = None


class ProductCategoryPublic(ProductCategoryBase):
    id: uuid.UUID


# SizeCategory
class SizeCategoryBase(BaseModel):
    name: str


class SizeCategoryUpdate(BaseModel):
    name: str | None = None


class SizeCategoryCreate(SizeCategoryBase): ...


class SizeCategoryPublic(SizeCategoryBase):
    id: uuid.UUID


# ProductSize
class ProductSizeBase(BaseModel):
    size_name: str
    sort_order: int


class ProductSizeCreate(ProductSizeBase):
    size_category_id: uuid.UUID


class ProductSizeUpdate(BaseModel):
    size_name: str | None = None
    sort_order: int | None = None
    size_category_id: uuid.UUID | None = None


class ProductSizePublic(ProductSizeBase):
    id: uuid.UUID
    size_category_id: uuid.UUID


# ProductColor
class ProductColorBase(BaseModel):
    color_name: str
    color_code: str
    sort_order: int


class ProductColorCreate(ProductColorBase):
    pass


class ProductColorUpdate(BaseModel):
    color_name: str | None = None
    color_code: str | None = None
    sort_order: int | None = None


class ProductColorPublic(ProductColorBase):
    id: uuid.UUID


# ProductImage
class ProductImageBase(BaseModel):
    image_path: str
    sort_order: int


class ProductImageCreate(ProductImageBase):
    product_item_id: uuid.UUID


class ProductImageUpdate(BaseModel):
    image_path: str | None = None
    sort_order: int | None = None
    product_item_id: uuid.UUID | None = None


class ProductImagePublic(ProductImageBase):
    id: uuid.UUID
    product_item_id: uuid.UUID


# Supplier
class SupplierBase(BaseModel):
    name: str


class SupplierCreate(SupplierBase):
    pass


class SupplierUpdate(BaseModel):
    name: str | None = None


class SupplierPublic(SupplierBase):
    id: uuid.UUID


# SupplyBatch
class SupplyBatchBase(BaseModel):
    quantity_received: int
    cost_per_unit: int


class SupplyBatchCreate(SupplyBatchBase):
    product_item_id: uuid.UUID
    supplier_id: uuid.UUID


class SupplyBatchUpdate(BaseModel):
    quantity_received: int | None = None
    quantity_remaining: int | None = None
    cost_per_unit: int | None = None


class SupplyBatchPublic(SupplyBatchBase):
    id: uuid.UUID
    received_date: datetime
    product_item_id: uuid.UUID
    supplier_id: uuid.UUID
    quantity_remaining: int


# ProductItem
class ProductItemBase(BaseModel):
    sale_price: int
    in_stock: int
    sku: str


class ProductItemCreate(ProductItemBase):
    product_id: uuid.UUID
    color_id: uuid.UUID
    size_id: uuid.UUID


class ProductItemUpdate(BaseModel):
    sale_price: int | None = None
    in_stock: int | None = None


class ProductItemPublic(ProductItemBase):
    id: uuid.UUID
    product_id: uuid.UUID
    color_id: uuid.UUID
    size_id: uuid.UUID
