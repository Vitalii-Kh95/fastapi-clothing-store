from abc import ABC, abstractmethod
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import joinedload
from sqlmodel.ext.asyncio.session import AsyncSession

from ..adapters.orm.orders import orders_table
from ..adapters.orm.products import products_table
from ..domain.order import Order, OrderLine
from ..domain.product import Product


class ProductRepository(ABC):
    @abstractmethod
    async def add(self, product: Product) -> Product:
        pass

    @abstractmethod
    async def get_by_id(self, product_id: int) -> Optional[Product]:
        pass

    @abstractmethod
    async def list_all(self) -> List[Product]:
        pass


class SQLAlchemyProductRepository(ProductRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def add(self, product: Product) -> Product:
        self.session.add(product)
        await self.session.flush([product])
        return product

    async def get_by_id(self, product_id: int) -> Optional[Product]:
        stmt = select(Product).where(products_table.c.id == product_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_all(self) -> list[Product]:
        stmt = select(Product)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())


class OrderRepository(ABC):
    @abstractmethod
    async def add(self, order: Order) -> Order:
        pass

    @abstractmethod
    async def get_by_id(self, order_id: int) -> Optional[Order]:
        pass

    @abstractmethod
    async def list_by_user(self, user_id: int) -> List[Order]:
        pass


class SQLAlchemyOrderRepository(OrderRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def add(self, order: Order) -> Order:
        self.session.add(order)
        await self.session.flush([order])
        # Set order_id on order_lines after flush
        for item in order.order_lines:
            item.order_id = order.id
        return order

    async def get_by_id(self, order_id: int) -> Optional[Order]:
        stmt = select(Order).where(orders_table.c.id == order_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_user(self, user_id: int) -> list[Order]:
        stmt = select(Order).where(orders_table.c.user_id == user_id)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
