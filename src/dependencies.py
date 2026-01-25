from typing import AsyncGenerator

# from sqlmodel import Session
# from src.database import engine
from src.shop.service_layer.uow import SQLAlchemyUnitOfWork

# def get_session():
#     with Session(engine) as session:
#         yield session


# Dependency for FastAPI
# I use this to do simple crud operations right in controllers.
# In order to not overload service layer with functions that just repeat repository methods
async def get_uow() -> AsyncGenerator[SQLAlchemyUnitOfWork, None]:
    async with SQLAlchemyUnitOfWork() as uow:
        yield uow
