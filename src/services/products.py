from uuid import UUID

from src.app.schemas import ProductFilters
from src.repositories.products import ProductReadModel, ProductRepository


class ProductService:
    # The repo is injected from outside — ProductService never constructs it.
    # This means you can pass SQLProductRepository today and
    # ElasticsearchProductRepository tomorrow with zero changes here.
    def __init__(self, repo: ProductRepository):
        self.repo = repo

    async def list_products(
        self,
        filters: ProductFilters,
        page: int = 1,
        page_size: int = 20,
    ) -> list[ProductReadModel]:
        offset = (page - 1) * page_size
        return await self.repo.search(filters, limit=page_size, offset=offset)

    async def get_product(self, product_id: UUID) -> ProductReadModel | None:
        return await self.repo.get_by_id(product_id)
