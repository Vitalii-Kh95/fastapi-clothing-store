#!/usr/bin/env python3
"""
Step 4: Update ProductImage.image_path in the database to local static paths.

Run after download_images.py saves images to static/images/.

Usage:
    python dev/update_image_paths.py --manifest dev/image_manifest_downloaded.json

Images must already be at static/images/{product_id}_{color_id}_{sort_order}{ext}.
The DB will store /static/images/{filename} as the new image_path, served via
FastAPI StaticFiles mounted at /static.

To mount static files in main.py:
    from fastapi.staticfiles import StaticFiles
    app.mount("/static", StaticFiles(directory="static"), name="static")
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from src.models.products import ProductImage
from src.settings import settings

DB_URL = (
    f"postgresql+psycopg2://postgres:{settings.DB_PASSWORD}"
    f"@{settings.DB_HOST}:{settings.DB_PORT}/postgres"
)
engine = create_engine(DB_URL, echo=False)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True, help="Path to image_manifest_downloaded.json")
    args = parser.parse_args()

    manifest = json.loads(Path(args.manifest).read_text())

    # (product_id, color_id, sort_order) → /static/images/{filename}
    path_map: dict[tuple[str, str, int], str] = {}
    for product in manifest:
        pid = product["product_id"]
        for variant in product["color_variants"]:
            cid = variant["color_id"]
            for img in variant["images"]:
                local_path = img.get("local_path")
                if local_path:
                    filename = Path(local_path).name
                    path_map[(pid, cid, img["sort_order"])] = f"/static/images/{filename}"

    print(f"Path updates to apply: {len(path_map):,}")

    with Session(engine) as session:
        images = session.scalars(select(ProductImage)).all()
        updated = 0
        for img in images:
            key = (str(img.product_id), str(img.color_id), img.sort_order)
            if key in path_map:
                img.image_path = path_map[key]
                updated += 1
        session.commit()

    print(f"Updated {updated:,} ProductImage rows")


if __name__ == "__main__":
    main()
