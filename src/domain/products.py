# from dataclasses import dataclass, field
# from datetime import date, datetime, timezone
# from typing import Optional
# from uuid import UUID, uuid4


# def _utc_now() -> datetime:
#     return datetime.now(timezone.utc)


# class OutOfStock(Exception):
#     pass


# @dataclass(unsafe_hash=True)
# class OrderLine:
#     orderid: str
#     sku: str
#     qty: int


# class Batch:
#     def __init__(self, ref: str, sku: str, qty: int, eta: Optional[date]):
#         self.reference = ref
#         self.sku = sku
#         self.eta = eta
#         self._purchased_quantity = qty
#         self._allocations: set[OrderLine] = set()

#     def __repr__(self):
#         return f"<Batch {self.reference}>"

#     def __eq__(self, other):
#         if not isinstance(other, Batch):
#             return False
#         return other.reference == self.reference

#     def __hash__(self):
#         return hash(self.reference)

#     def __gt__(self, other):
#         if self.eta is None:
#             return False
#         if other.eta is None:
#             return True
#         return self.eta > other.eta

#     def allocate(self, line: OrderLine):
#         if self.can_allocate(line):
#             self._allocations.add(line)

#     def deallocate(self, line: OrderLine):
#         if line in self._allocations:
#             self._allocations.remove(line)

#     @property
#     def allocated_quantity(self) -> int:
#         return sum(line.qty for line in self._allocations)

#     @property
#     def available_quantity(self) -> int:
#         return self._purchased_quantity - self.allocated_quantity

#     def can_allocate(self, line: OrderLine) -> bool:
#         return self.sku == line.sku and self.available_quantity >= line.qty


# class Product:
#     """Product Aggregate"""

#     def __init__(
#         self,
#         name: str,
#         model_number: str,
#         description: str,
#         product_category_id: UUID,
#         brand_id: UUID | None = None,
#         about: Optional[dict] = None,
#         product_items: list["ProductItem"] | None = None,
#         reviews: list["ProductReview"] | None = None,
#         id: UUID | None = None,
#     ):
#         self.id = id
#         self.name = name
#         self.model_number = model_number
#         self.description = description
#         self.product_category_id = product_category_id
#         self.brand_id = brand_id
#         self.about = about
#         self.product_items = product_items if product_items else []
#         self.reviews = reviews if reviews else []


# class ProductItem:
#     """Product variant with specific SKU, price, and stock."""

#     def __init__(
#         self,
#         sku: str,
#         base_prise: int,
#         color: str,
#         size: str,
#         batches: list["Batch"] | None = None,
#         images: list["ProductImage"] | None = None,
#         version_number: int = 0,
#     ):
#         self.sku = sku
#         self.base_price = base_prise
#         self.color = color
#         self.size = size
#         self.images = images if images else []
#         self.batches = batches if batches else []
#         self.version_number = version_number

#     @property
#     def in_stock(self) -> int:
#         return sum(b.available_quantity for b in self.batches)

#     def allocate(self, line: "OrderLine") -> str:
#         try:
#             batch = next(b for b in sorted(self.batches) if b.can_allocate(line))
#             batch.allocate(line)
#             self.version_number += 1
#             return batch.reference
#         except StopIteration as e:
#             raise OutOfStock(f"Out of stock for sku {line.sku}") from e


# @dataclass
# class Brand:
#     """Brand entity."""

#     name: str
#     description: str
#     id: UUID = field(default_factory=uuid4)


# @dataclass
# class ProductCategory:
#     """Product category with hierarchical structure."""

#     category_name: str
#     category_image: str
#     category_description: str
#     size_category_id: Optional[UUID] = None
#     parent_category_id: Optional[UUID] = None
#     id: UUID = field(default_factory=uuid4)

#     subcategories: list["ProductCategory"] = field(default_factory=list)


# @dataclass
# class SizeCategory:
#     """Size category (e.g., Clothing, Shoes)."""

#     name: str
#     id: UUID = field(default_factory=uuid4)


# @dataclass
# class ProductSize:
#     """Product size within a size category."""

#     size_name: str
#     sort_order: int
#     size_category_id: Optional[UUID] = None
#     id: UUID = field(default_factory=uuid4)


# @dataclass
# class ProductColor:
#     """Product color option."""

#     color_name: str
#     color_code: str
#     sort_order: int = 0
#     id: UUID = field(default_factory=uuid4)


# @dataclass
# class ProductImage:
#     """Product item image."""

#     image_path: str
#     product_item_id: UUID
#     sort_order: int = 0
#     id: UUID = field(default_factory=uuid4)


# @dataclass
# class ProductReview:
#     """Product review by user."""

#     rating: int
#     text: str
#     product_id: UUID
#     user_profile_id: UUID
#     id: UUID = field(default_factory=uuid4)
#     created_at: datetime = field(default_factory=_utc_now)


# @dataclass
# class Supplier:
#     """Supplier entity."""

#     name: str
#     id: UUID = field(default_factory=uuid4)


# @dataclass
# class SupplyBatch:
#     """Supply batch for inventory tracking."""

#     quantity_received: int
#     cost_per_unit: int
#     product_item_id: UUID
#     supplier_id: UUID
#     received_date: datetime
#     quantity_remaining: int = 0
#     id: UUID = field(default_factory=uuid4)
