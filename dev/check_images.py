#!/usr/bin/env python3
"""
Diagnostic: count and inspect product images in the database.
Run from the project root: python dev/check_images.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import create_engine, func, select, text
from sqlalchemy.orm import Session

from src.models.products import Product, ProductImage, ProductItem
from src.settings import settings

DB_URL = (
    f"postgresql+psycopg2://postgres:{settings.DB_PASSWORD}"
    f"@{settings.DB_HOST}:{settings.DB_PORT}/postgres"
)
engine = create_engine(DB_URL, echo=False)

with Session(engine) as session:
    total_products = session.scalar(select(func.count()).select_from(Product))
    total_items = session.scalar(select(func.count()).select_from(ProductItem))
    total_images = session.scalar(select(func.count()).select_from(ProductImage))

    # How many images does each product_item have?
    images_per_item = session.execute(
        select(ProductImage.product_item_id, func.count().label("n"))
        .group_by(ProductImage.product_item_id)
    ).all()

    counts = [row.n for row in images_per_item]
    items_with_images = len(counts)
    items_without_images = total_items - items_with_images

    # Distribution
    from collections import Counter
    dist = Counter(counts)

    # Products that have at least one item with at least one image
    products_with_any_image = session.scalar(
        select(func.count(func.distinct(ProductItem.product_id))).where(
            ProductItem.id.in_(
                select(ProductImage.product_item_id).distinct()
            )
        )
    )

    # Sample of image URLs to see what they look like
    sample_urls = session.scalars(select(ProductImage.image_path).limit(5)).all()

print(f"{'─' * 45}")
print(f"  Products total:             {total_products:>8,}")
print(f"  Products with ≥1 image:     {products_with_any_image:>8,}")
print(f"  Products with NO image:     {total_products - products_with_any_image:>8,}")
print(f"{'─' * 45}")
print(f"  ProductItems total:         {total_items:>8,}")
print(f"  Items with images:          {items_with_images:>8,}")
print(f"  Items without images:       {items_without_images:>8,}")
print(f"{'─' * 45}")
print(f"  ProductImages total:        {total_images:>8,}")
if counts:
    print(f"  Avg images per item*:       {sum(counts)/len(counts):>8.1f}")
    print(f"  Max images per item*:       {max(counts):>8,}")
    print(f"  (* only items that have any)")
print(f"{'─' * 45}")
print(f"  Images-per-item distribution (items that have images):")
for n_imgs in sorted(dist):
    bar = "█" * min(dist[n_imgs] // 100, 40)
    print(f"    {n_imgs:>2} image(s): {dist[n_imgs]:>6,}  {bar}")
print(f"{'─' * 45}")
print(f"  Sample URLs:")
for url in sample_urls:
    print(f"    {url[:90]}")
