import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import select
from sqlmodel import col

from src.database import DEFAULT_SESSION_FACTORY
from src.models.products import Product, ProductCategory


async def main():
    async with DEFAULT_SESSION_FACTORY() as session:
        stmt = select(Product.id, Product.name, ProductCategory.category_name).join(
            ProductCategory, Product.product_category_id == ProductCategory.id
        )
        result = await session.execute(stmt)
        rows = result.mappings().all()
        with open(Path(__file__).parent / "product_names.jsonl", "w") as f:
            for row in rows:
                f.write(
                    json.dumps(
                        {
                            "id": str(row["id"]),
                            "name": row["name"],
                            "category": row["category_name"],
                        }
                    )
                    + "\n"
                )


asyncio.run(main())
