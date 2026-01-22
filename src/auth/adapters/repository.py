# import abc
# import uuid
# from typing import Any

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
