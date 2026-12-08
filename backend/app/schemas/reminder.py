"""Pydantic schemas for Event Reminder endpoints."""

from typing import Optional, Union

from pydantic import BaseModel, Field, field_validator


class ReminderEventData(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    start_time: Optional[str] = None
    description: Optional[str] = None
    Start: Optional[str] = None
    End: Optional[str] = None
    owner_id: Optional[int] = Field(default=None, gt=0)

    @field_validator("owner_id", mode="before")
    @classmethod
    def coerce_owner_id(cls, v: Optional[Union[int, str]]) -> Optional[int]:
        if v is None or v == "":
            return None
        try:
            return int(v)
        except (TypeError, ValueError) as exc:
            raise ValueError("owner_id must be a positive integer") from exc


class SendReminderItem(BaseModel):
    title: Optional[str] = Field(default=None, max_length=255)
    description: Optional[str] = None
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    Start: Optional[str] = None
    End: Optional[str] = None
    owner_id: Optional[int] = Field(default=None, gt=0)
    event_id: Optional[int] = Field(default=None, gt=0)

    @field_validator("owner_id", mode="before")
    @classmethod
    def coerce_owner_id(cls, v: Optional[Union[int, str]]) -> Optional[int]:
        if v is None or v == "":
            return None
        try:
            return int(v)
        except (TypeError, ValueError) as exc:
            raise ValueError("owner_id must be a positive integer") from exc
