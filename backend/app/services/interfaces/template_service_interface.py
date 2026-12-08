"""Template service contract."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP
from models.template import Template
from schemas.template import (
    TemplateCreate,
    TemplatePreviewRequest,
    TemplatePreviewResponse,
    TemplateUpdate,
)


class TemplateServiceInterface(ABC):
    @abstractmethod
    def create_template(self, template: TemplateCreate, user_id: int) -> Template:
        raise NotImplementedError

    @abstractmethod
    def get_templates(
        self,
        category: Optional[str] = None,
        user_id: Optional[int] = None,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
    ) -> List[Template]:
        raise NotImplementedError

    @abstractmethod
    def get_template(self, template_id: int, user_id: int) -> Template:
        raise NotImplementedError

    @abstractmethod
    def update_template(
        self, template_id: int, template_update: TemplateUpdate, user_id: int
    ) -> Template:
        raise NotImplementedError

    @abstractmethod
    def delete_template(self, template_id: int, user_id: int) -> bool:
        raise NotImplementedError

    @abstractmethod
    def preview_template(
        self,
        template_id: int,
        preview_request: TemplatePreviewRequest,
        user_id: int,
    ) -> TemplatePreviewResponse:
        raise NotImplementedError

    @abstractmethod
    def render_template(self, template_content: str, data: Dict[str, Any]) -> str:
        raise NotImplementedError
