import re
import uuid
from datetime import datetime, timezone
from typing import TYPE_CHECKING, Any

from sqlalchemy import event
from sqlmodel import JSON, Column, Field, Relationship, SQLModel

from ..app.schemas import ProductReviewBase

if TYPE_CHECKING:
    from .auth import UserProfile
    from .promotions import ProductItemPromotion


# Review
class ProductReview(ProductReviewBase, table=True):
    __tablename__ = "products_reviews"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime
    is_verified: bool = Field(default=False)
    user_profile_id: uuid.UUID = Field(foreign_key="user_profiles.id")
    product_id: uuid.UUID = Field(foreign_key="products.id")

    user_profile: "UserProfile" = Relationship(back_populates="reviews")
    product: "Product" = Relationship(back_populates="reviews")


# Junction table must be defined first so both sides can reference it directly
class ProductProductTag(SQLModel, table=True):
    __tablename__ = "product_product_tags"  # type: ignore
    product_id: uuid.UUID = Field(foreign_key="products.id", primary_key=True)
    tag_id: uuid.UUID = Field(foreign_key="product_tags.id", primary_key=True)


class ProductTag(SQLModel, table=True):
    __tablename__ = "product_tags"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    name: str = Field(unique=True)

    products: list["Product"] = Relationship(
        back_populates="tags", link_model=ProductProductTag
    )


# Product
class Product(SQLModel, table=True):
    __tablename__ = "products"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    name: str
    slug: str | None = Field(default=None, unique=True, index=True)
    description: str
    gender: str | None = Field(default=None)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    about: dict[Any, Any] = Field(sa_column=Column(JSON), default_factory=dict)
    product_category_id: uuid.UUID = Field(foreign_key="product_categories.id")
    brand_id: uuid.UUID = Field(foreign_key="brands.id")

    product_items: list["ProductItem"] = Relationship(back_populates="product")
    product_images: list["ProductImage"] = Relationship(back_populates="product")
    reviews: list["ProductReview"] = Relationship(back_populates="product")
    tags: list["ProductTag"] = Relationship(
        back_populates="products", link_model=ProductProductTag
    )


@event.listens_for(Product, "before_insert")
def _set_product_slug(mapper, connection, target: Product) -> None:
    if not target.slug:
        base = re.sub(r"[^a-z0-9]+", "-", target.name.lower()).strip("-")
        target.slug = f"{base}-{str(target.id)[:8]}"


# Brand
class Brand(SQLModel, table=True):
    __tablename__ = "brands"  # type: ignore
    name: str
    description: str
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)


# ProductCategory
class ProductCategory(SQLModel, table=True):
    __tablename__ = "product_categories"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    category_name: str
    category_image: str | None = Field(default=None)
    category_description: str | None = Field(default=None)
    size_category_id: uuid.UUID = Field(foreign_key="size_categories.id")
    parent_category_id: uuid.UUID | None = Field(
        default=None, foreign_key="product_categories.id", nullable=True
    )

    product_categories: list["ProductCategory"] = Relationship(
        back_populates="parent_category",
        sa_relationship_kwargs={"remote_side": "ProductCategory.id"},
    )
    size_category: "SizeCategory" = Relationship()
    parent_category: "ProductCategory" = Relationship(
        back_populates="product_categories"
    )


# SizeCategory
class SizeCategory(SQLModel, table=True):
    __tablename__ = "size_categories"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    name: str


# ProductSize
class ProductSize(SQLModel, table=True):
    __tablename__ = "product_sizes"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    size_name: str
    sort_order: int
    size_category_id: uuid.UUID = Field(foreign_key="size_categories.id")

    product_items: list["ProductItem"] = Relationship(back_populates="size")


# ProductColor
class ProductColor(SQLModel, table=True):
    __tablename__ = "product_colors"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    color_name: str
    color_code: str
    sort_order: int

    product_items: list["ProductItem"] = Relationship(back_populates="color")
    product_images: list["ProductImage"] = Relationship(back_populates="color")


# ProductImage
class ProductImage(SQLModel, table=True):
    """One image for a specific product colour variant. is_primary marks the card thumbnail."""

    __tablename__ = "product_images"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    image_path: str
    sort_order: int
    is_primary: bool = Field(default=False)
    product_id: uuid.UUID = Field(foreign_key="products.id")
    color_id: uuid.UUID = Field(foreign_key="product_colors.id")

    product: "Product" = Relationship(back_populates="product_images")
    color: "ProductColor" = Relationship(back_populates="product_images")


# Supplier
class Supplier(SQLModel, table=True):
    __tablename__ = "suppliers"  # type: ignore
    name: str
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)


class SupplyBatch(SQLModel, table=True):
    __tablename__ = "supply_batches"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    quantity_received: int
    cost_per_unit: int
    product_item_id: uuid.UUID = Field(foreign_key="product_items.id")
    supplier_id: uuid.UUID = Field(foreign_key="suppliers.id")
    received_date: datetime
    quantity_remaining: int

    product_item: "ProductItem" = Relationship(back_populates="supply_batches")
    supplier: "Supplier" = Relationship()


class ProductItem(SQLModel, table=True):
    __tablename__ = "product_items"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    product_id: uuid.UUID = Field(foreign_key="products.id")
    color_id: uuid.UUID = Field(foreign_key="product_colors.id")
    size_id: uuid.UUID = Field(foreign_key="product_sizes.id")
    sale_price: int
    original_price: int | None = Field(default=None)
    in_stock: int
    sku: str
    version: int = Field(default=0)

    product: "Product" = Relationship(back_populates="product_items")
    color: "ProductColor" = Relationship(back_populates="product_items")
    size: "ProductSize" = Relationship(back_populates="product_items")
    supply_batches: list["SupplyBatch"] = Relationship(back_populates="product_item")
    promotions: list["ProductItemPromotion"] = Relationship(
        back_populates="product_item"
    )
