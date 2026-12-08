"""Pydantic schemas for Message resources."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class MessageBase(BaseModel):
    threadId: str = Field(..., min_length=1, max_length=255)
    content: str = Field(..., min_length=1)
    dName: Optional[str] = Field(default=None, max_length=255)


class MessageCreate(MessageBase):
    pass


class MessageUpdate(BaseModel):
    threadId: Optional[str] = Field(default=None, min_length=1, max_length=255)
    content: Optional[str] = Field(default=None, min_length=1)
    dName: Optional[str] = Field(default=None, max_length=255)


class MessageSearch(BaseModel):
    content: str = Field(..., min_length=1)
    dName: str = Field(..., min_length=1, max_length=255)


class MessageRead(MessageBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
