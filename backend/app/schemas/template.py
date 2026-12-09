"""Pydantic schemas for Template resources."""

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field

from core.constants import TemplateCategory


class TemplateBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=128)
    content: str = Field(..., min_length=1)
    category: TemplateCategory
    variables: List[str] = Field(default_factory=list)


class TemplateCreate(TemplateBase):
    pass


class TemplateUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=128)
    content: Optional[str] = Field(default=None, min_length=1)
    category: Optional[TemplateCategory] = None
    variables: Optional[List[str]] = None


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
