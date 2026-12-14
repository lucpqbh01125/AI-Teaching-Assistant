"""Generic SQLAlchemy BaseRepository implementation."""

from typing import Generic, List, Optional, Type, TypeVar

from sqlalchemy.orm import Session

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP, MAX_LIMIT
from repositories.interfaces.base_repository_interface import BaseRepositoryInterface

ModelT = TypeVar("ModelT")


def clamp_pagination(skip: int, limit: int) -> tuple[int, int]:
    """Clamp pagination parameters to safe non-negative bounds."""
    safe_skip = max(int(skip), 0)
    safe_limit = max(1, min(int(limit), MAX_LIMIT))
    return safe_skip, safe_limit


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
        safe_skip, safe_limit = clamp_pagination(skip, limit)
        query = self.db.query(self.model)
        if hasattr(self.model, "is_deleted"):
            query = query.filter(self.model.is_deleted.is_(False))
        return (
            query
            .order_by(self.model.id)
            .offset(safe_skip)
            .limit(safe_limit)
            .all()
        )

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

    def rollback(self) -> None:
        self.db.rollback()

    def refresh(self, entity: ModelT) -> ModelT:
        self.db.refresh(entity)
        return entity
