from datetime import date
from uuid import UUID

from src.shop.domain.order import OrderLine

from ..domain.products import Batch, Product, ProductItem, ProductReview
from .uow import AbstractUnitOfWork


class ProductService:
    def __init__(self, uow: AbstractUnitOfWork):
        self.uow: AbstractUnitOfWork = uow

    # Чцвствуешь бред Я просто дублирую функции репозитория?
    async def add_product(
        self,
        name: str,
        model_number: str,
        description: str,
        product_category_id: UUID,
        brand_id: UUID | None = None,
        about: dict | None = None,
        product_items: list["ProductItem"] | None = None,
        reviews: list["ProductReview"] | None = None,
    ) -> Product:
        async with self.uow as uow:
            product = Product(
                name=name,
                model_number=model_number,
                description=description,
                product_category_id=product_category_id,
                brand_id=brand_id,
                about=about,
                product_items=product_items,
                reviews=reviews,
            )
            product = await uow.products.add(
                product
            )  # Почему таргумент и возвращаяемое значение одно и тоже
            return product

    async def get_product(self, product_id: int) -> Product: ...

    async def get_all_products(self) -> list[Product]: ...


# async def add_batch(
#     ref: str,
#     sku: str,
#     qty: int,
#     eta: date | None,
#     uow: AbstractUnitOfWork,
# ):
#     async with uow:
#         product = uow.products.get(sku=sku)
#         if product is None:
#             product = ProductItem(sku, batches=[])
#             uow.products.add(product)
#         product.batches.append(Batch(ref, sku, qty, eta))


# async def allocate(
#     orderid: str,
#     sku: str,
#     qty: int,
#     uow: AbstractUnitOfWork,
# ) -> str:
#     line = OrderLine(orderid, sku, qty)
#     async with uow:
#         product = uow.products.get(sku=line.sku)
#         if product is None:
#             raise InvalidSku(f"Invalid sku {line.sku}")
#         batchref = product.allocate(line)
#     return batchref
