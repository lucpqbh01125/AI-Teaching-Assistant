"""Pydantic schemas for Template resources."""

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator

from core.constants import TemplateCategory


class TemplateBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=128)
    content: str = Field(..., min_length=1, max_length=50000)
    category: TemplateCategory
    variables: List[str] = Field(default_factory=list, max_length=100)

    model_config = ConfigDict(str_strip_whitespace=True)


class TemplateCreate(TemplateBase):
    pass


class TemplateUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=128)
    content: Optional[str] = Field(default=None, min_length=1, max_length=50000)
    category: Optional[TemplateCategory] = None
    variables: Optional[List[str]] = Field(default=None, max_length=100)

    model_config = ConfigDict(str_strip_whitespace=True)

    @model_validator(mode="after")
    def reject_null_required_fields(self) -> "TemplateUpdate":
        for field_name in ("name", "content", "category", "variables"):
            if field_name in self.model_fields_set and getattr(self, field_name) is None:
                raise ValueError(f"{field_name} cannot be null")
        return self


class Template(TemplateBase):
    id: int
    owner_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class TemplatePreviewRequest(BaseModel):
    sample_data: Dict[str, Any] = Field(default_factory=dict)


class TemplatePreviewResponse(BaseModel):
    template_id: int
    rendered_content: str
    missing_variables: List[str] = Field(default_factory=list)
    used_variables: List[str] = Field(default_factory=list)
