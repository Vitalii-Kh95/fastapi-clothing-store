from typing import Annotated

from fastapi import APIRouter, Depends, Request

from src.services.products import ProductService
from src.utils.jsonapi import CollectionDocument, MetaDocument, ResourceObject

from .schemas import (
    FilterConfig,
    JsonApiResponse,
    PaginationParams,
    ProductAttributes,
    ProductFilters,
    ProductReadModel,
)

# default_response_class sets Content-Type: application/vnd.api+json on every endpoint in this router without repeating it per method
products_router: APIRouter = APIRouter(
    prefix="/products", tags=["products"], default_response_class=JsonApiResponse
)


def get_product_service() -> ProductService:
    return ProductService()


@products_router.get("/filter-config")
async def get_filter_config(
    service: Annotated[ProductService, Depends(get_product_service)],
) -> MetaDocument[FilterConfig]:
    """Return available filter options: categories and their valid sizes."""
    categories = await service.get_filter_config()
    return MetaDocument(meta=FilterConfig(categories=categories))


@products_router.get("")
async def list_products(
    request: Request,
    filters: Annotated[ProductFilters, Depends()],
    pagination: Annotated[PaginationParams, Depends()],
    service: Annotated[ProductService, Depends(get_product_service)],
) -> CollectionDocument[ProductAttributes]:
    """Return a paginated, filtered list of products."""
    items, total = await service.list_products(
        filters, pagination.page, pagination.page_size
    )
    return CollectionDocument(
        data=[
            ResourceObject(
                id=str(p.id),
                type="products",
                attributes=ProductAttributes.model_validate(p),
            )
            for p in items
        ],
        links=CollectionDocument.build_pagination_links(
            request,
            pagination.page,
            total_pages=(total + pagination.page_size - 1) // pagination.page_size,
        ),
    )
