import uuid
from datetime import datetime

from sqlmodel import JSON, Column, Field, Relationship, SQLModel

from models.users import UserProfile


# Review
class ProductReviewBase(SQLModel):
    rating: int
    text: str


class ProductReview(ProductReviewBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    user_profile_id: uuid.UUID = Field(foreign_key="user_profile.id")
    product_id: uuid.UUID = Field(foreign_key="product.id")

    user_profile: "UserProfile" = Relationship(back_populates="reviews")
    product: "Product" = Relationship(back_populates="reviews")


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


# Product
class ProductBase(SQLModel):
    description: str


class Product(ProductBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    about: dict = Field(sa_column=Column(JSON), default_factory=dict)
    product_category: uuid.UUID = Field(foreign_key="product_category.id")
    brand_id: uuid.UUID = Field(foreign_key="brand.id")

    product_items: list["ProductItem"] = Relationship(back_populates="product")


class ProductCreate(ProductBase):
    about: dict


class ProductUpdate(SQLModel):
    description: str | None = None
    about: dict | None = None


class ProductPublic(ProductBase):
    id: uuid.UUID
    about: dict


# Brand
class BrandBase(SQLModel):
    name: str
    description: str


class Brand(BrandBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)


class BrandCreate(BrandBase): ...


class BrandUpdate(SQLModel):
    name: str | None = None
    description: str | None = None


class BrandPublic(BrandBase):
    id: uuid.UUID


# ProductCategory
class ProductCategoryBase(SQLModel):
    category_name: str
    category_image: str
    category_description: str


class ProductCategory(ProductCategoryBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    size_category_id: uuid.UUID = Field(foreign_key="size_category.id")
    parent_category_id: uuid.UUID = Field(
        foreign_key="product_category.id", nullable=True
    )

    product_categories: list["ProductCategory"] = Relationship(
        back_populates="parent_category"
    )
    size_category: "SizeCategory" = Relationship(back_populates="product_categories")
    parent_category: "ProductCategory" = Relationship(
        back_populates="product_categories"
    )


class ProductCategoryUpdate(SQLModel):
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
class SizeCategoryBase(SQLModel):
    name: str


class SizeCategory(SizeCategoryBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)


class SizeCategoryUpdate(SQLModel):
    name: str | None = None


class SizeCategoryCreate(SizeCategoryBase): ...


class SizeCategoryPublic(SizeCategoryBase):
    id: uuid.UUID


# ProductSize
class ProductSizeBase(SQLModel):
    size_name: str
    sort_order: int


class ProductSize(ProductSizeBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    size_category_id: uuid.UUID = Field(foreign_key="size_category.id")

    product_items: list["ProductItem"] = Relationship(back_populates="size")


class ProductSizeCreate(ProductSizeBase):
    size_category_id: uuid.UUID


class ProductSizeUpdate(SQLModel):
    size_name: str | None = None
    sort_order: int | None = None
    size_category_id: uuid.UUID | None = None


class ProductSizePublic(ProductSizeBase):
    id: uuid.UUID
    size_category_id: uuid.UUID


# ProductColor
class ProductColorBase(SQLModel):
    color_name: str
    color_code: str
    sort_order: int


class ProductColor(ProductColorBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)

    product_items: list["ProductItem"] = Relationship(back_populates="color")


class ProductColorCreate(ProductColorBase):
    pass


class ProductColorUpdate(SQLModel):
    color_name: str | None = None
    color_code: str | None = None
    sort_order: int | None = None


class ProductColorPublic(ProductColorBase):
    id: uuid.UUID


# ProductImage
class ProductImageBase(SQLModel):
    image_path: str
    sort_order: int


class ProductImage(ProductImageBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    product_item_id: uuid.UUID = Field(foreign_key="product_item.id")

    product_item: "ProductItem" = Relationship(back_populates="product_images")


class ProductImageCreate(ProductImageBase):
    product_item_id: uuid.UUID


class ProductImageUpdate(SQLModel):
    image_path: str | None = None
    sort_order: int | None = None
    product_item_id: uuid.UUID | None = None


class ProductImagePublic(ProductImageBase):
    id: uuid.UUID
    product_item_id: uuid.UUID


# Supplier
class SupplierBase(SQLModel):
    name: str


class Supplier(SupplierBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)


class SupplierCreate(SupplierBase):
    pass


class SupplierUpdate(SQLModel):
    name: str | None = None


class SupplierPublic(SupplierBase):
    id: uuid.UUID


# Table supply_batches {
#   id uuid [pk]
#   product_item_id uuid [ref: > product_items.id]
#   supplier_id uuid [ref: > suppliers.id]
#   received_date datetime
#   quantity_received int
#   quantity_remaining int
#   cost_per_unit int
# }


# SupplyBatch
class SupplyBatchBase(SQLModel):
    quantity_received: int
    cost_per_unit: int


class SupplyBatch(SupplyBatchBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    product_item_id: uuid.UUID = Field(foreign_key="product_item.id")
    supplier_id: uuid.UUID = Field(foreign_key="supplier.id")
    received_date: datetime
    quantity_remaining: int

    product_item: "ProductItem" = Relationship(back_populates="supply_batches")
    supplier: "Supplier" = Relationship(back_populates="supply_batches")


class SupplyBatchCreate(SupplyBatchBase):
    product_item_id: uuid.UUID
    supplier_id: uuid.UUID


class SupplyBatchUpdate(SQLModel):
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
class ProductItemBase(SQLModel):
    sale_price: int
    in_stock: int
    sku: str


class ProductItem(ProductItemBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    product_id: uuid.UUID = Field(foreign_key="product.id")
    color_id: uuid.UUID = Field(foreign_key="product_color.id")
    size_id: uuid.UUID = Field(foreign_key="product_size.id")

    product_images: list["ProductImage"] = Relationship(back_populates="product_item")
    product: "Product" = Relationship(back_populates="product_items")
    color: "ProductColor" = Relationship(back_populates="product_items")
    size: "ProductSize" = Relationship(back_populates="product_items")


class ProductItemCreate(ProductItemBase):
    product_id: uuid.UUID
    color_id: uuid.UUID
    size_id: uuid.UUID


class ProductItemUpdate(SQLModel):
    sale_price: int | None = None
    in_stock: int | None = None


class ProductItemPublic(ProductItemBase):
    id: uuid.UUID
    product_id: uuid.UUID
    color_id: uuid.UUID
    size_id: uuid.UUID
