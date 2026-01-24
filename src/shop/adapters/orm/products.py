from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Integer,
    JSON,
    String,
    Table,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from src.shop.adapters.orm.registry import mapper_registry, metadata
from src.shop.domain.product import (
    Brand,
    Product,
    ProductCategory,
    ProductColor,
    ProductImage,
    ProductItem,
    ProductReview,
    ProductSize,
    SizeCategory,
    Supplier,
    SupplyBatch,
)

# ============================================================================
# Table Definitions
# ============================================================================

brands_table = Table(
    "brands",
    metadata,
    Column("id", UUID(as_uuid=True), primary_key=True),
    Column("name", String(120), nullable=False),
    Column("description", String(500), nullable=False),
)

size_categories_table = Table(
    "size_categories",
    metadata,
    Column("id", UUID(as_uuid=True), primary_key=True),
    Column("name", String(120), nullable=False),
)

product_categories_table = Table(
    "product_categories",
    metadata,
    Column("id", UUID(as_uuid=True), primary_key=True),
    Column("category_name", String(120), nullable=False),
    Column("category_image", String(500), nullable=False),
    Column("category_description", String(500), nullable=False),
    Column("size_category_id", UUID(as_uuid=True), ForeignKey("size_categories.id")),
    Column("parent_category_id", UUID(as_uuid=True), ForeignKey("product_categories.id")),
)

products_table = Table(
    "products",
    metadata,
    Column("id", UUID(as_uuid=True), primary_key=True),
    Column("name", String(120), nullable=False, index=True),
    Column("description", String(500), nullable=False),
    Column("about", JSON, default=dict),
    Column("product_category_id", UUID(as_uuid=True), ForeignKey("product_categories.id")),
    Column("brand_id", UUID(as_uuid=True), ForeignKey("brands.id")),
    Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False),
)

product_colors_table = Table(
    "product_colors",
    metadata,
    Column("id", UUID(as_uuid=True), primary_key=True),
    Column("color_name", String(50), nullable=False),
    Column("color_code", String(10), nullable=False),
    Column("sort_order", Integer, default=0),
)

product_sizes_table = Table(
    "product_sizes",
    metadata,
    Column("id", UUID(as_uuid=True), primary_key=True),
    Column("size_name", String(50), nullable=False),
    Column("sort_order", Integer, nullable=False),
    Column("size_category_id", UUID(as_uuid=True), ForeignKey("size_categories.id")),
)

product_items_table = Table(
    "product_items",
    metadata,
    Column("id", UUID(as_uuid=True), primary_key=True),
    Column("sku", String(120), nullable=False, index=True),
    Column("sale_price", Integer, default=0),
    Column("in_stock", Integer, default=0),
    Column("product_id", UUID(as_uuid=True), ForeignKey("products.id"), nullable=False),
    Column("color_id", UUID(as_uuid=True), ForeignKey("product_colors.id")),
    Column("size_id", UUID(as_uuid=True), ForeignKey("product_sizes.id")),
    Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False),
    Column("version_number", Integer, nullable=False, server_default="0"),
)

product_images_table = Table(
    "product_images",
    metadata,
    Column("id", UUID(as_uuid=True), primary_key=True),
    Column("image_path", String(500), nullable=False),
    Column("sort_order", Integer, default=0),
    Column("product_item_id", UUID(as_uuid=True), ForeignKey("product_items.id"), nullable=False),
)

product_reviews_table = Table(
    "product_reviews",
    metadata,
    Column("id", UUID(as_uuid=True), primary_key=True),
    Column("rating", Integer, nullable=False),
    Column("text", String(1000), nullable=False),
    Column("product_id", UUID(as_uuid=True), ForeignKey("products.id"), nullable=False),
    Column("user_profile_id", UUID(as_uuid=True), nullable=False),
    Column("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False),
)

suppliers_table = Table(
    "suppliers",
    metadata,
    Column("id", UUID(as_uuid=True), primary_key=True),
    Column("name", String(120), nullable=False),
)

supply_batches_table = Table(
    "supply_batches",
    metadata,
    Column("id", UUID(as_uuid=True), primary_key=True),
    Column("quantity_received", Integer, nullable=False),
    Column("cost_per_unit", Integer, nullable=False),
    Column("product_item_id", UUID(as_uuid=True), ForeignKey("product_items.id"), nullable=False),
    Column("supplier_id", UUID(as_uuid=True), ForeignKey("suppliers.id"), nullable=False),
    Column("received_date", DateTime(timezone=True), nullable=False),
    Column("quantity_remaining", Integer, default=0),
)

# ============================================================================
# Imperative Mappings
# ============================================================================


def start_mappers():
    """Initialize all imperative mappings. Call once at application startup."""

    mapper_registry.map_imperatively(Brand, brands_table)

    mapper_registry.map_imperatively(SizeCategory, size_categories_table)

    mapper_registry.map_imperatively(
        ProductCategory,
        product_categories_table,
        properties={
            "subcategories": relationship(
                ProductCategory,
                backref="parent_category",
                remote_side=[product_categories_table.c.id],
            ),
        },
    )

    mapper_registry.map_imperatively(ProductColor, product_colors_table)

    mapper_registry.map_imperatively(ProductSize, product_sizes_table)

    mapper_registry.map_imperatively(Supplier, suppliers_table)

    mapper_registry.map_imperatively(
        ProductImage,
        product_images_table,
    )

    mapper_registry.map_imperatively(
        SupplyBatch,
        supply_batches_table,
    )

    mapper_registry.map_imperatively(
        ProductItem,
        product_items_table,
        properties={
            "product_images": relationship(ProductImage, backref="product_item"),
            "supply_batches": relationship(SupplyBatch, backref="product_item"),
        },
    )

    mapper_registry.map_imperatively(
        ProductReview,
        product_reviews_table,
    )

    mapper_registry.map_imperatively(
        Product,
        products_table,
        properties={
            "product_items": relationship(ProductItem, backref="product"),
            "reviews": relationship(ProductReview, backref="product"),
        },
    )
