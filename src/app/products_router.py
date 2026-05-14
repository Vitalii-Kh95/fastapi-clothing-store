from typing import Annotated

from fastapi import APIRouter, Depends

from src.services.products import ProductService

from .schemas import PaginatedResponse, PaginationParams, ProductFilters, ProductReadModel

products_router: APIRouter = APIRouter(prefix="/products", tags=["products"])


def get_product_service() -> ProductService:
    return ProductService()


@products_router.get("/filter-config")
async def get_filter_config(
    service: Annotated[ProductService, Depends(get_product_service)],
) -> list[dict]:
    """Return available filter options: categories and their valid sizes."""
    return await service.get_filter_config()


@products_router.get("")
async def list_products(
    filters: Annotated[ProductFilters, Depends()],
    pagination: Annotated[PaginationParams, Depends()],
    service: Annotated[ProductService, Depends(get_product_service)],
) -> PaginatedResponse[ProductReadModel]:
    """Return a paginated, filtered list of products."""
    return await service.list_products(filters, pagination.page, pagination.page_size)
