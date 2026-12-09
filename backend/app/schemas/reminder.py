"""Pydantic schemas for Event Reminder endpoints."""

from typing import Optional, Union

from pydantic import BaseModel, ConfigDict, Field, field_validator


def _coerce_positive_owner_id(v: Optional[Union[int, str]]) -> Optional[int]:
    if v is None or v == "":
        return None
    if isinstance(v, bool):
        raise ValueError("owner_id must be a positive integer")
    try:
        return int(v)
    except (TypeError, ValueError) as exc:
        raise ValueError("owner_id must be a positive integer") from exc


class ReminderEventData(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    start_time: Optional[str] = Field(default=None, max_length=64)
    description: Optional[str] = Field(default=None, max_length=5000)
    Start: Optional[str] = Field(default=None, max_length=64)
    End: Optional[str] = Field(default=None, max_length=64)
    owner_id: Optional[int] = Field(default=None, gt=0)

    model_config = ConfigDict(str_strip_whitespace=True)

    @field_validator("owner_id", mode="before")
    @classmethod
    def coerce_owner_id(cls, v: Optional[Union[int, str]]) -> Optional[int]:
        return _coerce_positive_owner_id(v)


class SendReminderItem(BaseModel):
    title: Optional[str] = Field(default=None, max_length=255)
    description: Optional[str] = Field(default=None, max_length=5000)
    start_time: Optional[str] = Field(default=None, max_length=64)
    end_time: Optional[str] = Field(default=None, max_length=64)
    Start: Optional[str] = Field(default=None, max_length=64)
    End: Optional[str] = Field(default=None, max_length=64)
    owner_id: Optional[int] = Field(default=None, gt=0)
    event_id: Optional[int] = Field(default=None, gt=0)

    model_config = ConfigDict(str_strip_whitespace=True)

    @field_validator("owner_id", mode="before")
    @classmethod
    def coerce_owner_id(cls, v: Optional[Union[int, str]]) -> Optional[int]:
        return _coerce_positive_owner_id(v)
