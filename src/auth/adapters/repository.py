import uuid
from abc import ABC, abstractmethod
from typing import Any, Optional

from passlib.hash import pbkdf2_sha256
from sqlalchemy import select
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from ..app.schemas import UserProfileCreate
from ..models import UserProfile


def generate_passwd_hash(password: str) -> str:
    hash = pbkdf2_sha256.hash(password)
    return hash


class UserProfileRepository(ABC):
    @abstractmethod
    async def add(self, user_data: UserProfileCreate) -> UserProfile:
        pass

    @abstractmethod
    async def get_by_id(self, user_id: Any) -> Optional[UserProfile]:
        pass

    @abstractmethod
    async def get_by_email(self, email: str) -> Optional[UserProfile]:
        pass

    @abstractmethod
    async def list(self) -> list[UserProfile]:
        pass


class SQLAlchemyUserProfileRepository(UserProfileRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def add(self, user_data: UserProfileCreate) -> UserProfile:
        user_data_dict = user_data.model_dump()
        new_user = UserProfile(**user_data_dict)
        new_user.hashed_password = generate_passwd_hash(user_data_dict["password"])
        self.session.add(new_user)
        await self.session.flush()
        await self.session.refresh(new_user)
        return new_user

    async def get_by_id(self, user_id: uuid.UUID) -> Optional[UserProfile]:
        stmt = select(UserProfile).where(UserProfile.id == user_id)
        result = await self.session.exec(stmt)
        return result.one_or_none()

    async def get_by_email(self, email: str) -> Optional[UserProfile]:
        statement = select(UserProfile).where(UserProfile.email == email)
        result = await self.session.exec(statement)
        user = result.one_or_none()
        return user

    async def list(self) -> list[UserProfile]:
        stmt = select(UserProfile)
        result = await self.session.exec(stmt)
        return list(result.all())


# from sqlmodel import Session, select

# # from src.models.products import SupplyBatch, SupplyBatchCreate, SupplyBatchPublic


# class AbstractRepository(abc.ABC):
#     @abc.abstractmethod
#     def add(self, batch: Any) -> Any:
#         raise NotImplementedError

#     @abc.abstractmethod
#     def get(self, reference: Any) -> Any:
#         raise NotImplementedError


# class SqlAlchemyRepository(AbstractRepository):
#     def __init__(self, session: Session):
#         self.session = session

#     def add(self, batch: SupplyBatchCreate):
#         self.session.add(batch)

#     def get(self, reference: uuid.UUID) -> SupplyBatch:
#         statement = select(SupplyBatch).filter_by(reference=reference)
#         return self.session.exec(statement).one()

#     def list(self) -> list[SupplyBatch]:
#         statement = select(SupplyBatch)
#         return list(self.session.exec(statement).all())
