from typing import TYPE_CHECKING
from uuid import UUID

from src.app.schemas import ProductFilters, ProductReadModel
from src.services.products_repo import ProductRepository, SQLProductRepository

from ..database import DEFAULT_SESSION_FACTORY

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import async_sessionmaker
    from sqlmodel.ext.asyncio.session import AsyncSession


class ProductService:
    def __init__(
        self,
        session_factory: "async_sessionmaker[AsyncSession]" = DEFAULT_SESSION_FACTORY,
        repo: "ProductRepository | None" = None,
    ):
        self.repo = repo or SQLProductRepository(session_factory)

    async def list_products(
        self,
        filters: ProductFilters,
        page: int = 1,
        page_size: int = 20,
    ):
        items, total = await self.repo.search(
            filters, limit=page_size, offset=(page - 1) * page_size
        )
        return items, total

    async def get_product(self, product_id: UUID) -> ProductReadModel | None:
        return await self.repo.get_by_id(product_id)

    async def get_filter_config(self) -> list[dict]:
        return await self.repo.get_filter_config()
