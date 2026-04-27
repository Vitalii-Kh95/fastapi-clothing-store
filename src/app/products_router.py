from typing import Annotated, AsyncGenerator

from fastapi import APIRouter, Depends
from sqlmodel.ext.asyncio.session import AsyncSession

from src.database import DEFAULT_SESSION_FACTORY
from src.repositories.products import SQLProductRepository
from src.services.products import ProductService
from .schemas import PaginationParams, ProductFilters, ProductReadModel

products_router: APIRouter = APIRouter(prefix="/products", tags=["products"])


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with DEFAULT_SESSION_FACTORY() as session:
        yield session


def get_product_service(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> ProductService:
    return ProductService(SQLProductRepository(session))


@products_router.get("")
async def list_products(
    filters: Annotated[ProductFilters, Depends()],
    pagination: Annotated[PaginationParams, Depends()],
    service: Annotated[ProductService, Depends(get_product_service)],
) -> list[ProductReadModel]:
    return await service.list_products(filters, pagination.page, pagination.page_size)
