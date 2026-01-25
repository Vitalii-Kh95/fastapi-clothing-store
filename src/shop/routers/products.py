from typing import Annotated, Any

from fastapi import APIRouter, Body, Depends, HTTPException, status
from fastapi.responses import JSONResponse

from src.dependencies import get_uow
from src.shop.service_layer.uow import SQLAlchemyUnitOfWork

from ..domain.products import Product
from ..schemas.products import (
    ProductCreate,
    ProductPublic,
)
from ..service_layer.services import ProductService

products_router: APIRouter = APIRouter(prefix="", tags=["products"])
# product_service: ProductService = ProductService(SQLAlchemyUnitOfWork())


@products_router.post(
    "/products", response_model=ProductPublic, status_code=status.HTTP_201_CREATED
)
async def add_product(
    product: ProductCreate, uow: Annotated[SQLAlchemyUnitOfWork, Depends(get_uow)]
):
    new_product = Product(**product.model_dump())
    async with uow:
        new_product = await uow.products.add(new_product)

    return new_product


@products_router.get(
    "/products",
    status_code=status.HTTP_200_OK,
    response_model=list[ProductPublic],
)
async def get_all_products(uow: Annotated[SQLAlchemyUnitOfWork, Depends(get_uow)]):
    async with uow:
        products = await uow.products.list()
    return products


@products_router.get(
    "/product/{product_identifier}",
    status_code=status.HTTP_200_OK,
    response_model=ProductPublic,
)
async def get_product(
    id: Annotated[str, Body(embed=True)],
    uow: Annotated[SQLAlchemyUnitOfWork, Depends(get_uow)],
):
    async with uow:
        product = await uow.products.get_by_id(id)

    return product
