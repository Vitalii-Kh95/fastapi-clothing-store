#!/usr/bin/env python3
"""
Step 3: Delete products from the database where no colour variant has a downloaded image.

Run after download_images.py produces image_manifest_downloaded.json.
Always do a --dry-run first.

Usage:
    python dev/filter_broken_products.py --manifest dev/image_manifest_downloaded.json --dry-run
    python dev/filter_broken_products.py --manifest dev/image_manifest_downloaded.json

A product is deleted if:
  - it has no colour_variants at all (never had images in DB), OR
  - all colour_variants have has_at_least_one_image=false (every download failed)

Deletion order (FK constraints):
    product_images → order_lines → product_item_promotions → supply_batches
    → product_items → product_product_tags → products_reviews → products
"""
import argparse
import json
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import create_engine, delete, select
from sqlalchemy.orm import Session

from src.models.orders import OrderLine
from src.models.products import (
    Product,
    ProductImage,
    ProductItem,
    ProductProductTag,
    ProductReview,
    SupplyBatch,
)
from src.models.promotions import ProductItemPromotion
from src.settings import settings

DB_URL = (
    f"postgresql+psycopg2://postgres:{settings.DB_PASSWORD}"
    f"@{settings.DB_HOST}:{settings.DB_PORT}/postgres"
)
engine = create_engine(DB_URL, echo=False)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True, help="Path to image_manifest_downloaded.json")
    parser.add_argument("--dry-run", action="store_true", help="Print counts without deleting")
    args = parser.parse_args()

    manifest = json.loads(Path(args.manifest).read_text())

    dead_product_ids = [
        uuid.UUID(p["product_id"])
        for p in manifest
        if not any(v["has_at_least_one_image"] for v in p["color_variants"])
    ]
    print(f"Products to delete: {len(dead_product_ids):,} / {len(manifest):,}")

    if args.dry_run:
        print("Dry run — no changes made")
        return

    with Session(engine) as session:
        item_ids = [
            row.id
            for row in session.scalars(
                select(ProductItem).where(ProductItem.product_id.in_(dead_product_ids))
            ).all()
        ]
        print(f"Items to delete:    {len(item_ids):,}")

        session.execute(delete(ProductImage).where(ProductImage.product_id.in_(dead_product_ids)))
        session.execute(delete(OrderLine).where(OrderLine.product_item_id.in_(item_ids)))
        session.execute(
            delete(ProductItemPromotion).where(
                ProductItemPromotion.product_item_id.in_(item_ids)
            )
        )
        session.execute(delete(SupplyBatch).where(SupplyBatch.product_item_id.in_(item_ids)))
        session.execute(delete(ProductItem).where(ProductItem.product_id.in_(dead_product_ids)))
        session.execute(
            delete(ProductProductTag).where(
                ProductProductTag.product_id.in_(dead_product_ids)
            )
        )
        session.execute(
            delete(ProductReview).where(ProductReview.product_id.in_(dead_product_ids))
        )
        session.execute(delete(Product).where(Product.id.in_(dead_product_ids)))
        session.commit()

    print(f"Deleted {len(dead_product_ids):,} products and {len(item_ids):,} items")


if __name__ == "__main__":
    main()
