"""SQLAlchemy implementation of TemplateRepositoryInterface."""

from typing import List, Optional

from sqlalchemy import and_, desc
from sqlalchemy.orm import Session

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP, TemplateCategory
from models.template import Template
from repositories.base_repository import BaseRepository, clamp_pagination
from repositories.interfaces.template_repository_interface import (
    TemplateRepositoryInterface,
)
from schemas.template import TemplateCreate, TemplateUpdate


def _normalize_category(category: Optional[object]) -> Optional[str]:
    if category is None:
        return None
    return category.value if isinstance(category, TemplateCategory) else str(category)


class TemplateRepository(BaseRepository[Template], TemplateRepositoryInterface):
    def __init__(self, db: Session) -> None:
        super().__init__(db, Template)

    def create_template(self, template: TemplateCreate, owner_id: int) -> Template:
        data = template.model_dump()
        data["category"] = _normalize_category(data.get("category"))
        return self.add(Template(**data, owner_id=owner_id), commit=True)

    def get_owned(self, template_id: int, owner_id: int) -> Optional[Template]:
        return (
            self.db.query(Template)
            .filter(and_(Template.id == template_id, Template.owner_id == owner_id))
            .first()
        )

    def list_templates(
        self,
        *,
        owner_id: int,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
        category: Optional[str] = None,
    ) -> List[Template]:
        safe_skip, safe_limit = clamp_pagination(skip, limit)
        query = self.db.query(Template).filter(Template.owner_id == owner_id)
        if category is not None:
            query = query.filter(Template.category == _normalize_category(category))
        return (
            query.order_by(desc(Template.updated_at), desc(Template.id))
            .offset(safe_skip)
            .limit(safe_limit)
            .all()
        )

    _UPDATABLE_FIELDS = frozenset({"name", "content", "category", "variables"})

    def update_owned(
        self, template_id: int, template_update: TemplateUpdate, owner_id: int
    ) -> Optional[Template]:
        db_template = self.get_owned(template_id, owner_id)
        if db_template is None:
            return None
        update_data = template_update.model_dump(exclude_unset=True)
        if "category" in update_data:
            update_data["category"] = _normalize_category(update_data["category"])
        for key, value in update_data.items():
            if key in self._UPDATABLE_FIELDS:
                setattr(db_template, key, value)
        self.db.commit()
        self.db.refresh(db_template)
        return db_template

    def delete_owned(self, template_id: int, owner_id: int) -> bool:
        db_template = self.get_owned(template_id, owner_id)
        if db_template is None:
            return False
        self.delete(db_template, commit=True)
        return True
