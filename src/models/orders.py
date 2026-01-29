import uuid
from datetime import datetime
from typing import TYPE_CHECKING

# import stripe
from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from .auth import UserProfile
    from .payments import PaymentAttempt
    from .products import ProductItem
    from .shipments import Shipment


# OrderLine
class OrderLineBase(SQLModel):
    quantity: int
    price: int


class OrderLine(OrderLineBase, table=True):
    __tablename__ = "order_lines"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    product_item_id: uuid.UUID | None = Field(foreign_key="product_items.id")
    order_id: uuid.UUID | None = Field(foreign_key="orders.id")

    product_item: "ProductItem" = Relationship()
    order: "Order" = Relationship(back_populates="order_lines")


# Order
class Order(SQLModel, table=True):
    __tablename__ = "orders"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    order_date: datetime
    user_profile_id: uuid.UUID | None = Field(foreign_key="user_profiles.id")
    order_status_id: uuid.UUID | None = Field(foreign_key="order_statuses.id")

    user_profile: "UserProfile" = Relationship(back_populates="orders")
    order_status: "OrderStatus" = Relationship(back_populates="order")
    order_lines: list["OrderLine"] = Relationship(back_populates="order")
    shipments: list["Shipment"] = Relationship(back_populates="order")
    payment_attempts: list["PaymentAttempt"] = Relationship(back_populates="order")


class OrderStatus(SQLModel, table=True):
    __tablename__ = "order_statuses"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    name: str
    order: "Order" = Relationship(back_populates="order_status")
