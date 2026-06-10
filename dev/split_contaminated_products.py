#!/usr/bin/env python3
"""
Split Products where sibling_id grouping merged different product types (e.g. jacket + jeans).

Strategy:
  - The existing Product's category identifies the "winner" type that stays.
  - Each other type group gets a new Product row built from its JSONL records.
  - Reviews stay with the existing Product (they were generated against its UUID).
  - Tags are copied to every new Product.

Run from the project root:
    python dev/split_contaminated_products.py --dry-run
    python dev/split_contaminated_products.py
"""
import argparse
import json
import re
import sys
import uuid
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from sqlalchemy import delete

from src.models.products import (
    Brand,
    Product,
    ProductCategory,
    ProductItem,
    ProductProductTag,
    ProductReview,
)
from src.settings import settings

JSONL = Path("products_partial.jsonl")
BATCH = 50

DB_URL = (
    f"postgresql+psycopg2://postgres:{settings.DB_PASSWORD}"
    f"@{settings.DB_HOST}:{settings.DB_PORT}/postgres"
)
engine = create_engine(DB_URL, echo=False)

# ── Helpers ───────────────────────────────────────────────────────────────────

_NOISE = {"Categories"}


def _parse_seo_path(nav_path: str | None) -> list[str]:
    if not nav_path:
        return []
    parts = [p.strip() for p in nav_path.split(">")]
    return [p for p in parts[1:] if p not in _NOISE and not p.startswith("SHOP BY")]


def _base_name(name: str) -> str:
    return re.sub(r"\s+in\s+[\w\s]+$", "", name, flags=re.IGNORECASE).strip()


def _type_matches_category(product_type_name: str, category_name: str) -> bool:
    """'Jackets' matches 'Jackets & Coats'; 'Sweatshirts' matches 'Hoodies & Sweatshirts'."""
    a, b = product_type_name.lower(), category_name.lower()
    return a in b or b in a


def _find_winner(
    type_groups: dict[str | None, list],
    category_name: str | None,
) -> str | None:
    """Return the product_type_name that should stay in the existing Product row."""
    if category_name:
        matches = [
            ptype
            for ptype in type_groups
            if ptype and _type_matches_category(ptype, category_name)
        ]
        if len(matches) == 1:
            return matches[0]
    # Fallback: largest group
    return max(type_groups, key=lambda k: len(type_groups[k]))


# ── Load JSONL ────────────────────────────────────────────────────────────────

print("Loading JSONL…")
sku_to_record: dict[str, dict] = {}
with open(JSONL) as f:
    for line in f:
        r = json.loads(line)
        for v in r.get("variants", []):
            sku_to_record[v["sku"]] = r
print(f"  {len(sku_to_record):,} SKUs loaded")

# ── Identify contaminated products ────────────────────────────────────────────

print("Scanning for contaminated products…")
with Session(engine) as session:
    all_items = session.execute(
        select(ProductItem.product_id, ProductItem.sku)
    ).all()

product_type_sets: dict[uuid.UUID, set[str]] = defaultdict(set)
for product_id, sku in all_items:
    r = sku_to_record.get(sku)
    if r:
        product_type_sets[product_id].add(r["product_type_name"])

contaminated_ids = [pid for pid, types in product_type_sets.items() if len(types) > 1]
print(f"  {len(contaminated_ids)} contaminated products")

# ── Split ─────────────────────────────────────────────────────────────────────


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="Print plan without writing")
    args = parser.parse_args()

    split_count = 0
    new_product_count = 0
    items_moved = 0
    unresolved = 0
    reviews_deleted = 0

    with Session(engine) as session:
        if not args.dry_run:
            result = session.execute(
                delete(ProductReview).where(
                    ProductReview.product_id.in_(contaminated_ids)
                )
            )
            reviews_deleted = result.rowcount
            session.commit()
            print(f"Deleted {reviews_deleted} reviews from contaminated products")
        for i, product_id in enumerate(contaminated_ids):
            product = session.get(Product, product_id)
            if product is None:
                continue

            category = session.get(ProductCategory, product.product_category_id)
            category_name = category.category_name if category else None

            items = session.scalars(
                select(ProductItem).where(ProductItem.product_id == product_id)
            ).all()

            # Group items by product_type_name
            type_groups: dict[str | None, list[tuple[ProductItem, dict | None]]] = defaultdict(list)
            for item in items:
                r = sku_to_record.get(item.sku)
                type_groups[r["product_type_name"] if r else None].append((item, r))

            if len(type_groups) <= 1:
                continue

            winner_type = _find_winner(type_groups, category_name)

            if args.dry_run:
                print(
                    f"  [{i+1}] category={category_name!r:30} "
                    f"keep={winner_type!r} "
                    f"split={[t for t in type_groups if t != winner_type]}"
                )

            # Get existing tag IDs to copy to new products
            tag_ids = list(
                session.scalars(
                    select(ProductProductTag.tag_id).where(
                        ProductProductTag.product_id == product_id
                    )
                ).all()
            )

            for ptype_name, item_records in type_groups.items():
                if ptype_name == winner_type:
                    continue

                # Find a non-None JSONL record to use as template
                template = next((r for _, r in item_records if r), None)
                if template is None:
                    unresolved += 1
                    continue

                # Look up Brand (already exists — seeded from same JSONL)
                brand = session.scalar(
                    select(Brand).where(Brand.name == template["brand_name"])
                )
                brand_id = brand.id if brand else product.brand_id

                # Look up category: walk SEO path from leaf → root until we find a match
                seo = next(
                    (c for c in template.get("categories", []) if c["type"] == "SEO"), None
                )
                cat_parts = _parse_seo_path(seo["nav_path"] if seo else None) or [
                    template["product_type_name"]
                ]
                category_id = product.product_category_id  # fallback
                for cat_name in reversed(cat_parts):
                    found = session.scalar(
                        select(ProductCategory).where(
                            ProductCategory.category_name == cat_name
                        )
                    )
                    if found:
                        category_id = found.id
                        break

                new_product_count += 1

                if args.dry_run:
                    items_moved += len(item_records)
                    continue

                new_product = Product(
                    name=_base_name(template["name"]),
                    description=template.get("details", {}).get("brand_description") or "",
                    gender=template.get("gender"),
                    created_at=product.created_at,
                    about={"features": template.get("details", {}).get("features") or []},
                    product_category_id=category_id,
                    brand_id=brand_id,
                )
                session.add(new_product)
                session.flush()

                for tag_id in tag_ids:
                    session.add(
                        ProductProductTag(product_id=new_product.id, tag_id=tag_id)
                    )

                for item, _ in item_records:
                    item.product_id = new_product.id
                    items_moved += 1

            split_count += 1

            if not args.dry_run and split_count % BATCH == 0:
                session.commit()
                print(f"  {split_count} products split, {new_product_count} new products…")

        if not args.dry_run:
            session.commit()

    print()
    print(f"Products split:      {split_count}")
    print(f"New products:        {new_product_count}")
    print(f"Items moved:         {items_moved}")
    if unresolved:
        print(f"Unresolved (no JSONL match): {unresolved}")
    if not args.dry_run:
        print(f"Reviews deleted:     {reviews_deleted}")
    if args.dry_run:
        print("Dry run — no changes made")


if __name__ == "__main__":
    main()
