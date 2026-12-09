"""Generic base repository contract."""

from abc import ABC, abstractmethod
from typing import Generic, List, Optional, TypeVar

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP

ModelT = TypeVar("ModelT")


class BaseRepositoryInterface(ABC, Generic[ModelT]):
    @abstractmethod
    def get_by_id(self, entity_id: int) -> Optional[ModelT]:
        raise NotImplementedError

    @abstractmethod
    def list_all(
        self, skip: int = DEFAULT_SKIP, limit: int = DEFAULT_LIMIT
    ) -> List[ModelT]:
        raise NotImplementedError

    @abstractmethod
    def add(self, entity: ModelT, *, commit: bool = True) -> ModelT:
        raise NotImplementedError

    @abstractmethod
    def delete(self, entity: ModelT, *, commit: bool = True) -> None:
        raise NotImplementedError

    @abstractmethod
    def commit(self) -> None:
        raise NotImplementedError

    @abstractmethod
    def rollback(self) -> None:
        raise NotImplementedError

    @abstractmethod
    def refresh(self, entity: ModelT) -> ModelT:
        raise NotImplementedError
