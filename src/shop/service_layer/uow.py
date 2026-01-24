from abc import ABC, abstractmethod
from contextlib import asynccontextmanager
from typing import Any, AsyncGenerator, Dict

from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlmodel.ext.asyncio.session import AsyncSession

from src.auth.adapters.repository import (
    SQLAlchemyUserProfileRepository,
    UserProfileRepository,
)
from src.database import engine

from ..adapters.repositories import (
    OrderRepository,
    ProductRepository,
    SQLAlchemyOrderRepository,
    SQLAlchemyProductRepository,
)

async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class AbstractUnitOfWork(ABC):
    users: UserProfileRepository  # Abstract type
    products: ProductRepository
    orders: OrderRepository

    @abstractmethod
    async def commit(self): ...

    @abstractmethod
    async def rollback(self): ...

    async def __aenter__(self) -> "AbstractUnitOfWork":
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:
            await self.commit()
        else:
            await self.rollback()


# Unit of Work (UOW) Pattern
class SQLAlchemyUnitOfWork(AbstractUnitOfWork):
    def __init__(self, session_factory=async_session):
        self._session_factory = session_factory
        self._session: AsyncSession | None = None

    async def __aenter__(self) -> "SQLAlchemyUnitOfWork":
        self._session = self._session_factory()
        # Repositories are created here, sharing the same session
        self.users = SQLAlchemyUserProfileRepository(self._session)
        self.products = SQLAlchemyProductRepository(self._session)
        self.orders = SQLAlchemyOrderRepository(self._session)
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:
            await self.commit()
        else:
            await self.rollback()
        await self._session.close()  # type: ignore

    async def commit(self):
        await self._session.commit()  # type: ignore

    async def rollback(self):
        await self._session.rollback()  # type: ignore
