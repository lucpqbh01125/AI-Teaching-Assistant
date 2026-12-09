"""Pydantic schemas for Help Center support tickets."""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field

from core.constants import SUPPORT_DEFAULT_CATEGORY


class SupportTicketCreate(BaseModel):
    subject: str = Field(..., min_length=2, max_length=255)
    category: str = Field(default=SUPPORT_DEFAULT_CATEGORY, min_length=1, max_length=64)
    message: str = Field(..., min_length=5, max_length=4000)

    model_config = ConfigDict(str_strip_whitespace=True)


class SupportTicketResponse(BaseModel):
    id: int
    user_id: int
    subject: str
    category: str
    message: str
    status: str
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class SupportTicketListResponse(BaseModel):
    total: int
    items: List[SupportTicketResponse]
