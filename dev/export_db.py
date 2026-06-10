#!/usr/bin/env python3
"""
Export products, product_items, reviews, and categories from the database to JSON.

Image paths are resolved from image_manifest_downloaded.json so local paths
are embedded in the output rather than the original ASOS URLs.

Usage:
    python dev/export_db.py
    python dev/export_db.py --manifest dev/image_manifest_downloaded.json --out dev/db_export.json
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, selectinload

from src.models.products import (
    Brand,
    Product,
    ProductCategory,
    ProductImage,
    ProductItem,
    ProductReview,
    SizeCategory,
)
from src.settings import settings

DB_URL = (
    f"postgresql+psycopg2://postgres:{settings.DB_PASSWORD}"
    f"@{settings.DB_HOST}:{settings.DB_PORT}/postgres"
)
engine = create_engine(DB_URL, echo=False)


def _load_image_paths(manifest_path: Path) -> dict[tuple[str, str, int], str | None]:
    """Build a (product_id, color_id, sort_order) → local_path lookup from the manifest."""
    manifest = json.loads(manifest_path.read_text())
    paths: dict[tuple[str, str, int], str | None] = {}
    for product in manifest:
        pid = product["product_id"]
        for variant in product["color_variants"]:
            cid = variant["color_id"]
            for img in variant["images"]:
                paths[(pid, cid, img["sort_order"])] = img.get("local_path")
    return paths


def _serialize_categories(session: Session) -> list[dict]:
    """Export the full category tree as a flat list."""
    categories = session.scalars(
        select(ProductCategory).options(selectinload(ProductCategory.size_category))
    ).all()
    return [
        {
            "id": str(c.id),
            "category_name": c.category_name,
            "category_description": c.category_description,
            "category_image": c.category_image,
            "parent_category_id": str(c.parent_category_id) if c.parent_category_id else None,
            "size_category_id": str(c.size_category_id),
            "size_category_name": c.size_category.name,
        }
        for c in categories
    ]


def _serialize_products(
    session: Session,
    image_paths: dict[tuple[str, str, int], str | None],
) -> list[dict]:
    """Export products with nested items, images (local paths), and reviews."""
    products = session.scalars(
        select(Product).options(
            selectinload(Product.product_images).selectinload(ProductImage.color),
            selectinload(Product.product_items).selectinload(ProductItem.color),
            selectinload(Product.product_items).selectinload(ProductItem.size),
            selectinload(Product.reviews),
            selectinload(Product.tags),
        )
    ).all()

    # Brand name lookup
    brands = {str(b.id): b.name for b in session.scalars(select(Brand)).all()}

    out = []
    for p in products:
        images = [
            {
                "color_id": str(img.color_id),
                "color_name": img.color.color_name,
                "sort_order": img.sort_order,
                "is_primary": img.is_primary,
                "image_path": image_paths.get(
                    (str(p.id), str(img.color_id), img.sort_order),
                    img.image_path,  # fall back to DB value if not in manifest
                ),
            }
            for img in sorted(p.product_images, key=lambda i: (str(i.color_id), i.sort_order))
        ]

        items = [
            {
                "id": str(item.id),
                "color_id": str(item.color_id),
                "color_name": item.color.color_name,
                "color_code": item.color.color_code,
                "size_id": str(item.size_id),
                "size_name": item.size.size_name,
                "sale_price": item.sale_price,
                "original_price": item.original_price,
                "in_stock": item.in_stock,
                "sku": item.sku,
            }
            for item in p.product_items
        ]

        reviews = [
            {
                "id": str(r.id),
                "rating": r.rating,
                "text": r.text,
                "created_at": r.created_at.isoformat(),
                "is_verified": r.is_verified,
                "user_profile_id": str(r.user_profile_id),
            }
            for r in p.reviews
        ]

        out.append(
            {
                "id": str(p.id),
                "name": p.name,
                "slug": p.slug,
                "description": p.description,
                "gender": p.gender,
                "about": p.about,
                "category_id": str(p.product_category_id),
                "brand_id": str(p.brand_id),
                "brand_name": brands.get(str(p.brand_id)),
                "tags": [t.name for t in p.tags],
                "images": images,
                "items": items,
                "reviews": reviews,
            }
        )

    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Export DB to JSON")
    parser.add_argument(
        "--manifest",
        default="dev/image_manifest_downloaded.json",
        help="Path to image_manifest_downloaded.json",
    )
    parser.add_argument("--out", default="dev/db_export.json", help="Output path")
    args = parser.parse_args()

    manifest_path = Path(args.manifest)
    if not manifest_path.exists():
        print(f"Manifest not found: {manifest_path}")
        sys.exit(1)

    print("Loading image paths from manifest…")
    image_paths = _load_image_paths(manifest_path)

    print("Querying database…")
    with Session(engine) as session:
        categories = _serialize_categories(session)
        products = _serialize_products(session, image_paths)

    out = {
        "categories": categories,
        "products": products,
    }

    out_path = Path(args.out)
    out_path.write_text(json.dumps(out, indent=2))

    total_items = sum(len(p["items"]) for p in products)
    total_reviews = sum(len(p["reviews"]) for p in products)
    total_images = sum(len(p["images"]) for p in products)

    print(f"Exported:")
    print(f"  Categories:    {len(categories):,}")
    print(f"  Products:      {len(products):,}")
    print(f"  Product items: {total_items:,}")
    print(f"  Images:        {total_images:,}")
    print(f"  Reviews:       {total_reviews:,}")
    print(f"Output: {out_path}")


if __name__ == "__main__":
    main()
