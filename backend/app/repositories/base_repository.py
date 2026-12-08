"""Generic SQLAlchemy BaseRepository implementation."""

from typing import Generic, List, Optional, Type, TypeVar

from sqlalchemy.orm import Session

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP
from repositories.interfaces.base_repository_interface import BaseRepositoryInterface

ModelT = TypeVar("ModelT")


class BaseRepository(BaseRepositoryInterface[ModelT], Generic[ModelT]):
    model: Type[ModelT]

    def __init__(self, db: Session, model: Type[ModelT]) -> None:
        self.db = db
        self.model = model

    def get_by_id(self, entity_id: int) -> Optional[ModelT]:
        return self.db.query(self.model).filter(self.model.id == entity_id).first()

    def list_all(
        self, skip: int = DEFAULT_SKIP, limit: int = DEFAULT_LIMIT
    ) -> List[ModelT]:
        return self.db.query(self.model).offset(skip).limit(limit).all()

    def add(self, entity: ModelT, *, commit: bool = True) -> ModelT:
        self.db.add(entity)
        if commit:
            self.db.commit()
            self.db.refresh(entity)
        return entity

    def delete(self, entity: ModelT, *, commit: bool = True) -> None:
        self.db.delete(entity)
        if commit:
            self.db.commit()

    def commit(self) -> None:
        self.db.commit()

    def refresh(self, entity: ModelT) -> ModelT:
        self.db.refresh(entity)
        return entity
