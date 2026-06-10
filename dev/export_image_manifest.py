#!/usr/bin/env python3
"""
Step 1: Export image manifest from the database.
Run from the project root: python dev/export_image_manifest.py

Images are grouped by (product, color) — the natural unit since images
belong to a colour variant, not a size variant.

Outputs: dev/image_manifest.json
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, selectinload

from src.models.products import Product, ProductColor, ProductImage
from src.settings import settings

DB_URL = (
    f"postgresql+psycopg2://postgres:{settings.DB_PASSWORD}"
    f"@{settings.DB_HOST}:{settings.DB_PORT}/postgres"
)
engine = create_engine(DB_URL, echo=False)

OUTPUT = Path(__file__).parent / "image_manifest.json"

with Session(engine) as session:
    stmt = (
        select(Product)
        .options(
            selectinload(Product.product_images).selectinload(ProductImage.color)
        )
    )
    products = session.scalars(stmt).all()

    manifest = []
    for product in products:
        # Group images by color
        by_color: dict[str, dict] = {}
        for img in product.product_images:
            cid = str(img.color_id)
            if cid not in by_color:
                by_color[cid] = {
                    "color_id": cid,
                    "color_name": img.color.color_name,
                    "images": [],
                    "has_at_least_one_image": False,  # filled in by download_images.py
                }
            by_color[cid]["images"].append({
                "url": img.image_path,
                "sort_order": img.sort_order,
                "is_primary": img.is_primary,
            })

        # Sort images within each color by sort_order
        color_variants = []
        for variant in by_color.values():
            variant["images"].sort(key=lambda x: x["sort_order"])
            color_variants.append(variant)

        # Include all products — even those with no images — so the filter
        # step can identify and remove them
        manifest.append({
            "product_id": str(product.id),
            "color_variants": color_variants,
        })

OUTPUT.write_text(json.dumps(manifest, indent=2))

total_images = sum(
    len(v["images"]) for p in manifest for v in p["color_variants"]
)
variants_with_images = sum(
    1 for p in manifest for v in p["color_variants"] if v["has_at_least_one_image"]
)
products_with_images = sum(1 for p in manifest if p["color_variants"])
products_without = sum(1 for p in manifest if not p["color_variants"])
total_variants = sum(len(p["color_variants"]) for p in manifest)

print(f"Products total:             {len(manifest):,}")
print(f"  with colour variants:     {products_with_images:,}")
print(f"  no images in DB:          {products_without:,}")
print(f"Colour variants to download:{total_variants:,}")
print(f"Total image URLs:           {total_images:,}")
print(f"has_at_least_one_image:     false for all (set by download_images.py)")
print(f"Output:                     {OUTPUT}")
