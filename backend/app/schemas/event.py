"""Pydantic schemas for Calendar Event resources with UTC normalization."""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from core.constants import DEFAULT_REMINDER_MINUTES, MAX_REMINDER_MINUTES
from utils.datetime_utils import to_utc


def _validate_time_range(start_time: Optional[datetime], end_time: Optional[datetime]) -> None:
    if start_time is not None and end_time is not None:
        if to_utc(end_time) <= to_utc(start_time):
            raise ValueError("End time must be after start time")


def _normalize_event_type(value: Optional[str]) -> Optional[str]:
    if value is None:
        return None
    cleaned = value.strip().lower()
    return cleaned or None


class EventBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    start_time: datetime
    end_time: datetime
    location: Optional[str] = Field(default=None, max_length=255)
    reminder_minutes: int = Field(default=DEFAULT_REMINDER_MINUTES, ge=0, le=MAX_REMINDER_MINUTES)
    is_all_day: bool = False
    event_type: Optional[str] = Field(default=None, max_length=50)
    color: Optional[str] = Field(default=None, max_length=32)

    @field_validator("event_type")
    @classmethod
    def normalize_type(cls, v: Optional[str]) -> Optional[str]:
        return _normalize_event_type(v)

    @model_validator(mode="after")
    def check_time_range(self) -> "EventBase":
        _validate_time_range(self.start_time, self.end_time)
        return self


class EventCreate(EventBase):
    pass


class EventUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=255)
    description: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    location: Optional[str] = Field(default=None, max_length=255)
    reminder_minutes: Optional[int] = Field(default=None, ge=0, le=MAX_REMINDER_MINUTES)
    is_all_day: Optional[bool] = None
    event_type: Optional[str] = Field(default=None, max_length=50)
    color: Optional[str] = Field(default=None, max_length=32)

    @field_validator("event_type")
    @classmethod
    def normalize_type(cls, v: Optional[str]) -> Optional[str]:
        return _normalize_event_type(v)

    @model_validator(mode="after")
    def check_time_range(self) -> "EventUpdate":
        _validate_time_range(self.start_time, self.end_time)
        return self


class EventInDB(EventBase):
    id: int
    owner_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class EventResponse(EventInDB):
    pass


class EventListResponse(BaseModel):
    total: int
    items: List[EventResponse]

    model_config = ConfigDict(from_attributes=True)


class EventOverlapCheck(BaseModel):
    start_time: datetime
    end_time: datetime
    event_type: Optional[str] = Field(default=None, max_length=50)
    exclude_event_id: Optional[int] = Field(default=None, gt=0)

    @field_validator("event_type")
    @classmethod
    def normalize_type(cls, v: Optional[str]) -> Optional[str]:
        return _normalize_event_type(v)

    @model_validator(mode="after")
    def check_time_range(self) -> "EventOverlapCheck":
        _validate_time_range(self.start_time, self.end_time)
        return self
