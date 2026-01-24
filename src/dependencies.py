from typing import AsyncGenerator
from sqlmodel import Session

from src.database import engine
from src.shop.service_layer.uow import SQLAlchemyUnitOfWork, AbstractUnitOfWork

# def get_session():
#     with Session(engine) as session:
#         yield session


# Dependency for FastAPI
async def get_uow() -> AsyncGenerator[SQLAlchemyUnitOfWork, None]:
    async with SQLAlchemyUnitOfWork() as uow:
        yield uow
