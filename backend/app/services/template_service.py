"""Template management and variable rendering service with automatic variable extraction."""

import re
from typing import Any, Dict, List, Optional

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP, TEMPLATE_VARIABLE_REGEX
from core.exceptions import NotFoundError
from models.template import Template
from repositories.interfaces.template_repository_interface import TemplateRepositoryInterface
from schemas.template import (
    TemplateCreate,
    TemplatePreviewRequest,
    TemplatePreviewResponse,
    TemplateUpdate,
)
from services.interfaces.template_service_interface import TemplateServiceInterface

_VARIABLE_PATTERN = re.compile(TEMPLATE_VARIABLE_REGEX)


def _resolve_nested_value(obj: Dict[str, Any], path: str) -> Any:
    current: Any = obj
    for part in path.split("."):
        if isinstance(current, dict) and part in current:
            current = current[part]
        else:
            return None
    return current


class TemplateService(TemplateServiceInterface):
    """Service for managing templates and variable substitution."""

    def __init__(self, template_repo: TemplateRepositoryInterface) -> None:
        self._template_repo = template_repo

    def create_template(self, template: TemplateCreate, user_id: int) -> Template:
        extracted = self._extract_variables(template.content)
        enriched = template.model_copy(
            update={"variables": extracted or template.variables}
        )
        return self._template_repo.create_template(enriched, user_id)

    def get_templates(
        self,
        *,
        user_id: int,
        category: Optional[str] = None,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
    ) -> List[Template]:
        return self._template_repo.list_templates(
            owner_id=user_id,
            skip=skip,
            limit=limit,
            category=category,
        )

    def get_template(self, template_id: int, user_id: int) -> Template:
        template = self._template_repo.get_owned(template_id, user_id)
        if template is None:
            raise NotFoundError("Template not found")
        return template

    def update_template(
        self, template_id: int, template_update: TemplateUpdate, user_id: int
    ) -> Template:
        payload = template_update
        if template_update.content is not None and template_update.variables is None:
            payload = template_update.model_copy(
                update={"variables": self._extract_variables(template_update.content)}
            )
        result = self._template_repo.update_owned(template_id, payload, user_id)
        if result is None:
            raise NotFoundError("Template not found or not authorized")
        return result

    def delete_template(self, template_id: int, user_id: int) -> bool:
        if not self._template_repo.delete_owned(template_id, user_id):
            raise NotFoundError("Template not found or not authorized")
        return True

    def preview_template(
        self,
        template_id: int,
        preview_request: TemplatePreviewRequest,
        user_id: int,
    ) -> TemplatePreviewResponse:
        template = self.get_template(template_id, user_id)
        template_variables = self._extract_variables(template.content)

        used_variables: List[str] = []
        missing_variables: List[str] = []
        for var in template_variables:
            if _resolve_nested_value(preview_request.sample_data, var) is not None:
                used_variables.append(var)
            else:
                missing_variables.append(var)

        rendered = self.render_template(template.content, preview_request.sample_data)
        return TemplatePreviewResponse(
            template_id=template_id,
            rendered_content=rendered,
            missing_variables=missing_variables,
            used_variables=used_variables,
        )

    def render_template(self, template_content: str, data: Dict[str, Any]) -> str:
        """Single-pass variable substitution preventing second-order template injection."""
        def _replace(match: re.Match) -> str:
            value = _resolve_nested_value(data, match.group(1))
            return str(value) if value is not None else match.group(0)

        return _VARIABLE_PATTERN.sub(_replace, template_content)

    @staticmethod
    def _extract_variables(content: str) -> List[str]:
        seen = set()
        ordered: List[str] = []
        for var in _VARIABLE_PATTERN.findall(content):
            if var not in seen:
                seen.add(var)
                ordered.append(var)
        return ordered
