# from dataclasses import dataclass, field
# from datetime import datetime, timezone
# from typing import Optional
# from uuid import UUID, uuid4


# @dataclass
# class OrderStatus:
#     """Order status lookup entity."""

#     name: str
#     id: UUID = field(default_factory=uuid4)


# @dataclass
# class OrderLine:
#     """Line item in an order."""

#     quantity: int
#     price: int
#     product_item_id: UUID
#     order_id: Optional[UUID] = None
#     id: UUID = field(default_factory=uuid4)

#     @property
#     def subtotal(self) -> int:
#         return self.price * self.quantity


# @dataclass
# class Order:
#     """Order Aggregate Root.

#     References:
#     - user_profile_id: FK to auth.UserProfile (SQLModel)
#     - order_status_id: FK to OrderStatus
#     - Shipments and PaymentAttempts reference this order via SQLModel relationships
#     """

#     user_profile_id: UUID
#     order_date: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
#     order_status_id: Optional[UUID] = None
#     id: UUID = field(default_factory=uuid4)

#     order_lines: list["OrderLine"] = field(default_factory=list)

#     @property
#     def total(self) -> int:
#         return sum(line.subtotal for line in self.order_lines)

#     @property
#     def item_count(self) -> int:
#         return sum(line.quantity for line in self.order_lines)

#     def add_line(self, line: OrderLine):
#         """Add a line item to the order."""
#         line.order_id = self.id
#         self.order_lines.append(line)
