from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID, uuid4


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass
class Product:
    """Product Aggregate Root."""

    name: str
    description: str
    product_category_id: Optional[UUID] = None
    brand_id: Optional[UUID] = None
    about: dict = field(default_factory=dict)
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=_utc_now)

    product_items: list["ProductItem"] = field(default_factory=list)
    reviews: list["ProductReview"] = field(default_factory=list)


@dataclass
class ProductItem:
    """Product variant with specific SKU, price, and stock."""

    sku: str
    product_id: UUID
    sale_price: int = 0
    in_stock: int = 0
    color_id: Optional[UUID] = None
    size_id: Optional[UUID] = None
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=_utc_now)
    version_number: int = 0

    product_images: list["ProductImage"] = field(default_factory=list)
    supply_batches: list["SupplyBatch"] = field(default_factory=list)

    def update_stock(self, delta: int):
        new_stock = self.in_stock + delta
        if new_stock < 0:
            raise ValueError("Stock cannot go negative")
        self.in_stock = new_stock

    def reserve_stock(self, quantity: int):
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        if self.in_stock < quantity:
            raise ValueError(
                f"Insufficient stock. Available: {self.in_stock}, requested: {quantity}"
            )
        self.in_stock -= quantity


@dataclass
class Brand:
    """Brand entity."""

    name: str
    description: str
    id: UUID = field(default_factory=uuid4)


@dataclass
class ProductCategory:
    """Product category with hierarchical structure."""

    category_name: str
    category_image: str
    category_description: str
    size_category_id: Optional[UUID] = None
    parent_category_id: Optional[UUID] = None
    id: UUID = field(default_factory=uuid4)

    subcategories: list["ProductCategory"] = field(default_factory=list)


@dataclass
class SizeCategory:
    """Size category (e.g., Clothing, Shoes)."""

    name: str
    id: UUID = field(default_factory=uuid4)


@dataclass
class ProductSize:
    """Product size within a size category."""

    size_name: str
    sort_order: int
    size_category_id: Optional[UUID] = None
    id: UUID = field(default_factory=uuid4)


@dataclass
class ProductColor:
    """Product color option."""

    color_name: str
    color_code: str
    sort_order: int = 0
    id: UUID = field(default_factory=uuid4)


@dataclass
class ProductImage:
    """Product item image."""

    image_path: str
    product_item_id: UUID
    sort_order: int = 0
    id: UUID = field(default_factory=uuid4)


@dataclass
class ProductReview:
    """Product review by user."""

    rating: int
    text: str
    product_id: UUID
    user_profile_id: UUID
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=_utc_now)


@dataclass
class Supplier:
    """Supplier entity."""

    name: str
    id: UUID = field(default_factory=uuid4)


@dataclass
class SupplyBatch:
    """Supply batch for inventory tracking."""

    quantity_received: int
    cost_per_unit: int
    product_item_id: UUID
    supplier_id: UUID
    received_date: datetime
    quantity_remaining: int = 0
    id: UUID = field(default_factory=uuid4)
