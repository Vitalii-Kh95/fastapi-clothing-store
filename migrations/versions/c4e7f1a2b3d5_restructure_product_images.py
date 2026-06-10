"""restructure_product_images

Move ProductImage FK from product_item_id to (product_id, color_id).
Add is_primary flag for product card thumbnail.

Revision ID: c4e7f1a2b3d5
Revises: 8e1a7f2fd86b
Create Date: 2026-06-09

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "c4e7f1a2b3d5"
down_revision: Union[str, Sequence[str], None] = "8e1a7f2fd86b"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add new columns as nullable first so we can populate them before constraining
    op.add_column("product_images", sa.Column("product_id", sa.UUID(), nullable=True))
    op.add_column("product_images", sa.Column("color_id", sa.UUID(), nullable=True))
    op.add_column(
        "product_images",
        sa.Column("is_primary", sa.Boolean(), server_default=sa.false(), nullable=False),
    )

    # Populate product_id and color_id from the product_item they were attached to
    op.execute("""
        UPDATE product_images pi
        SET product_id = pitem.product_id,
            color_id   = pitem.color_id
        FROM product_items pitem
        WHERE pi.product_item_id = pitem.id
    """)

    # Mark the first image per (product, colour) as primary
    op.execute("""
        UPDATE product_images
        SET is_primary = TRUE
        WHERE sort_order = 0
    """)

    # Make not nullable now that data is populated
    op.alter_column("product_images", "product_id", nullable=False)
    op.alter_column("product_images", "color_id", nullable=False)

    # Add FK constraints
    op.create_foreign_key(
        "fk_product_images_product_id",
        "product_images", "products",
        ["product_id"], ["id"],
    )
    op.create_foreign_key(
        "fk_product_images_color_id",
        "product_images", "product_colors",
        ["color_id"], ["id"],
    )

    # Drop the old FK and column
    op.drop_constraint("product_images_product_item_id_fkey", "product_images", type_="foreignkey")
    op.drop_column("product_images", "product_item_id")


def downgrade() -> None:
    op.add_column("product_images", sa.Column("product_item_id", sa.UUID(), nullable=True))

    # Best-effort restore: find any item for this (product, color) combination
    op.execute("""
        UPDATE product_images pi
        SET product_item_id = (
            SELECT pitem.id
            FROM product_items pitem
            WHERE pitem.product_id = pi.product_id
              AND pitem.color_id   = pi.color_id
            LIMIT 1
        )
    """)

    op.drop_constraint("fk_product_images_product_id", "product_images", type_="foreignkey")
    op.drop_constraint("fk_product_images_color_id", "product_images", type_="foreignkey")
    op.drop_column("product_images", "product_id")
    op.drop_column("product_images", "color_id")
    op.drop_column("product_images", "is_primary")

    op.create_foreign_key(
        "product_images_product_item_id_fkey",
        "product_images", "product_items",
        ["product_item_id"], ["id"],
    )
