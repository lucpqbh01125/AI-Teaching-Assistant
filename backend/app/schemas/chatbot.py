"""Pydantic schemas for AI Teaching Assistant Chatbot endpoints."""

from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ChatSendRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=4000)

    @field_validator("content")
    @classmethod
    def strip_content(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Message content cannot be empty")
        return cleaned


class ChatMessageResponse(BaseModel):
    id: int
    role: Literal["user", "ai"]
    content: str
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class ChatHistoryResponse(BaseModel):
    thread_id: str
    total: int
    items: List[ChatMessageResponse]


class ChatReplyResponse(BaseModel):
    thread_id: str
    user_message: ChatMessageResponse
    assistant_message: ChatMessageResponse
    sources: List[str] = Field(default_factory=list)
