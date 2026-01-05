import abc
from typing import Any


class AbstractRepository(abc.ABC):
    @abc.abstractmethod
    def add(self, batch: Any) -> Any:
        raise NotImplementedError

    @abc.abstractmethod
    def get(self, reference: Any) -> Any:
        raise NotImplementedError


class SqlAlchemyRepository(AbstractRepository): ...
