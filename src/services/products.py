from typing import TYPE_CHECKING, Any, Callable
from uuid import UUID

from src.app.schemas import ProductFilters
from src.repositories.products import (
    ProductReadModel,
    ProductRepository,
    SQLProductRepository,
)

from ..database import DEFAULT_SESSION_FACTORY

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import async_sessionmaker
    from sqlmodel.ext.asyncio.session import AsyncSession


class ProductService:
    # The repo is injected from outside — ProductService never constructs it.
    # This means you can pass SQLProductRepository today and
    # ElasticsearchProductRepository tomorrow with zero changes here.
    def __init__(
        self,
        repo_class: "Callable[[AsyncSession], ProductRepository]" = SQLProductRepository,
        session_factory: "async_sessionmaker[AsyncSession]" = DEFAULT_SESSION_FACTORY,
    ):
        self.repo_class = repo_class
        self.session_factory = session_factory

    async def list_products(
        self,
        filters: ProductFilters,
        page: int = 1,
        page_size: int = 20,
    ) -> list[ProductReadModel]:
        async with self.session_factory() as session:
            repo = self.repo_class(session)
            offset = (page - 1) * page_size
            return await repo.search(filters, limit=page_size, offset=offset)

    async def get_product(self, product_id: UUID) -> ProductReadModel | None:
        async with self.session_factory() as session:
            repo = self.repo_class(session)
            return await repo.get_by_id(product_id)
