from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Table,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from src.shop.adapters.orm.registry import mapper_registry, metadata
from src.shop.domain.order import Order, OrderLine, OrderStatus

# ============================================================================
# Table Definitions
# ============================================================================

order_statuses_table = Table(
    "order_statuses",
    metadata,
    Column("id", UUID(as_uuid=True), primary_key=True),
    Column("name", String(50), nullable=False),
)

orders_table = Table(
    "orders",
    metadata,
    Column("id", UUID(as_uuid=True), primary_key=True),
    Column("order_date", DateTime(timezone=True), server_default=func.now(), nullable=False),
    Column("user_profile_id", UUID(as_uuid=True), ForeignKey("user_profiles.id"), nullable=False),
    Column("order_status_id", UUID(as_uuid=True), ForeignKey("order_statuses.id")),
)

order_lines_table = Table(
    "order_lines",
    metadata,
    Column("id", UUID(as_uuid=True), primary_key=True),
    Column("quantity", Integer, nullable=False),
    Column("price", Integer, nullable=False),
    Column("product_item_id", UUID(as_uuid=True), ForeignKey("product_items.id"), nullable=False),
    Column("order_id", UUID(as_uuid=True), ForeignKey("orders.id"), nullable=False),
)

# ============================================================================
# Imperative Mappings
# ============================================================================


def start_mappers():
    """Initialize order-related imperative mappings."""

    mapper_registry.map_imperatively(OrderStatus, order_statuses_table)

    mapper_registry.map_imperatively(OrderLine, order_lines_table)

    mapper_registry.map_imperatively(
        Order,
        orders_table,
        properties={
            "order_lines": relationship(OrderLine, backref="order"),
        },
    )
