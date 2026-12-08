"""Template repository contract."""

from abc import abstractmethod
from typing import List, Optional

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP
from models.template import Template
from repositories.interfaces.base_repository_interface import BaseRepositoryInterface
from schemas.template import TemplateCreate, TemplateUpdate


class TemplateRepositoryInterface(BaseRepositoryInterface[Template]):
    @abstractmethod
    def create_template(self, template: TemplateCreate, owner_id: int) -> Template:
        raise NotImplementedError

    @abstractmethod
    def get_owned(self, template_id: int, owner_id: int) -> Optional[Template]:
        raise NotImplementedError

    @abstractmethod
    def list_templates(
        self,
        *,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
        category: Optional[str] = None,
        owner_id: Optional[int] = None,
    ) -> List[Template]:
        raise NotImplementedError

    @abstractmethod
    def update_owned(
        self, template_id: int, template_update: TemplateUpdate, owner_id: int
    ) -> Optional[Template]:
        raise NotImplementedError

    @abstractmethod
    def delete_owned(self, template_id: int, owner_id: int) -> bool:
        raise NotImplementedError
