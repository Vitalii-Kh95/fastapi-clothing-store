import asyncio

from src.database import DEFAULT_SESSION_FACTORY
from src.repositories.products import SQLProductRepository
from tests.factories import ProductFactory


async def main():
    # use real DB, not test SQLite
    ...


asyncio.run(main())
