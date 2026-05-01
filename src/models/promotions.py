import uuid
from datetime import datetime
from enum import Enum
from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from .products import ProductItem


class DiscountType(str, Enum):
    percentage = "percentage"
    fixed = "fixed"


class Promotion(SQLModel, table=True):
    __tablename__ = "promotions"  # type: ignore
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    name: str
    description: str
    discount_type: DiscountType
    discount_value: float  # percentage: 0–100, fixed: amount in cents
    start_date: datetime
    end_date: datetime | None = Field(default=None, nullable=True)
    is_active: bool = Field(default=True)

    product_item_links: list["ProductItemPromotion"] = Relationship(
        back_populates="promotion"
    )


class ProductItemPromotion(SQLModel, table=True):
    __tablename__ = "product_item_promotions"  # type: ignore
    product_item_id: uuid.UUID = Field(
        foreign_key="product_items.id", primary_key=True
    )
    promotion_id: uuid.UUID = Field(
        foreign_key="promotions.id", primary_key=True
    )

    promotion: Promotion = Relationship(back_populates="product_item_links")
    product_item: "ProductItem" = Relationship(back_populates="promotions")
