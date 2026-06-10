#!/usr/bin/env python3
"""
Re-seed product images from the original JSONL data.

The original seed used: colour_way_id == variant_colour_way_id
This dropped all images where colour_way_id is None (Standard2–5 shots).

Fixed filter: colour_way_id == variant_colour_way_id OR colour_way_id is None

Steps:
  1. For each JSONL record, look up the ProductItem by first variant SKU.
  2. Delete its existing ProductImage rows.
  3. Insert all images that pass the fixed filter.

Run from the project root: python dev/reseed_images.py
Add --dry-run to see counts without writing anything.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import create_engine, delete, select
from sqlalchemy.orm import Session

from src.models.products import ProductImage, ProductItem
from src.settings import settings

JSONL = Path("products_partial.jsonl")
BATCH = 500

DB_URL = (
    f"postgresql+psycopg2://postgres:{settings.DB_PASSWORD}"
    f"@{settings.DB_HOST}:{settings.DB_PORT}/postgres"
)
engine = create_engine(DB_URL, echo=False)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    processed = skipped_no_variants = skipped_not_in_db = skipped_no_images = 0
    total_deleted = total_inserted = 0

    with Session(engine) as session:
        with open(JSONL) as f:
            for line in f:
                r = json.loads(line)

                if not r.get("variants"):
                    skipped_no_variants += 1
                    continue

                first_v = r["variants"][0]
                sku = first_v["sku"]
                colour_way_id = first_v.get("colour_way_id")

                item = session.scalar(
                    select(ProductItem).where(ProductItem.sku == sku)
                )
                if item is None:
                    skipped_not_in_db += 1
                    continue

                images = [
                    img
                    for img in r.get("images", [])
                    if img.get("colour_way_id") in (colour_way_id, None)
                ]
                if not images:
                    skipped_no_images += 1
                    continue

                total_inserted += len(images)
                processed += 1

                if not args.dry_run:
                    deleted = session.execute(
                        delete(ProductImage).where(
                            ProductImage.product_id == item.product_id,
                            ProductImage.color_id == item.color_id,
                        )
                    ).rowcount
                    total_deleted += deleted

                    for sort_i, img in enumerate(images):
                        session.add(
                            ProductImage(
                                image_path=img["url"],
                                sort_order=sort_i,
                                is_primary=img.get("is_primary", False),
                                product_id=item.product_id,
                                color_id=item.color_id,
                            )
                        )

                if processed % BATCH == 0:
                    if not args.dry_run:
                        session.commit()
                    print(f"  {processed:,} records — {total_inserted:,} images")

        if not args.dry_run:
            session.commit()

    print()
    print(f"Records matched:        {processed:,}")
    print(f"Skipped (no variants):  {skipped_no_variants:,}")
    print(f"Skipped (not in DB):    {skipped_not_in_db:,}")
    print(f"Skipped (no images):    {skipped_no_images:,}")
    print(f"Images (would insert):  {total_inserted:,}" if args.dry_run else f"Images inserted:        {total_inserted:,}")
    if not args.dry_run:
        print(f"Old images deleted:     {total_deleted:,}")
    else:
        print("Dry run — no changes made")


if __name__ == "__main__":
    main()
