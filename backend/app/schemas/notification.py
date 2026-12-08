"""Pydantic schemas for Notification resources."""

from datetime import datetime
from typing import Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field, computed_field, model_validator

from models.notification import (
    NotificationEventStatus,
    NotificationGeneralStatus,
    NotificationRespondStatus,
    NotificationType,
)
from utils.datetime_utils import is_future


class NotificationBase(BaseModel):
    notification_type: NotificationType
    title: str = Field(..., min_length=1, max_length=255)
    message: str = Field(..., min_length=1)
    user_id: int = Field(..., gt=0)
    event_id: Optional[int] = Field(default=None, gt=0)
    scheduled_at: Optional[datetime] = None

    @model_validator(mode="after")
    def validate_by_notification_type(self) -> "NotificationBase":
        if self.notification_type == NotificationType.EVENT:
            if self.event_id is None:
                raise ValueError("event_id is required for EVENT notifications")
            if self.scheduled_at is not None:
                raise ValueError("scheduled_at must be null for EVENT notifications")
        elif self.notification_type == NotificationType.GENERAL:
            if self.event_id is not None:
                raise ValueError("event_id must be null for GENERAL notifications")
            if self.scheduled_at is None:
                raise ValueError("scheduled_at is required for GENERAL notifications")
            if not is_future(self.scheduled_at):
                raise ValueError("scheduled_at must be in the future for GENERAL notifications")
        else:  # RESPOND
            if self.event_id is not None:
                raise ValueError("event_id must be null for RESPOND notifications")
            if self.scheduled_at is not None:
                raise ValueError("scheduled_at must be null for RESPOND notifications")
        return self


class NotificationCreate(NotificationBase):
    pass


class NotificationUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=255)
    message: Optional[str] = Field(default=None, min_length=1)
    scheduled_at: Optional[datetime] = None
    event_status: Optional[NotificationEventStatus] = None
    respond_status: Optional[NotificationRespondStatus] = None
    general_status: Optional[NotificationGeneralStatus] = None


class NotificationRespondStatusUpdate(BaseModel):
    message: str = Field(..., min_length=1)
    respond_status: NotificationRespondStatus


class NotificationGeneralStatusUpdate(BaseModel):
    message: str = Field(..., min_length=1)
    general_status: NotificationGeneralStatus


class NotificationResponse(BaseModel):
    id: int
    notification_type: NotificationType
    title: str
    message: str
    user_id: int
    event_id: Optional[int] = None
    scheduled_at: Optional[datetime] = None
    event_status: Optional[NotificationEventStatus] = None
    respond_status: Optional[NotificationRespondStatus] = None
    general_status: Optional[NotificationGeneralStatus] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

    @computed_field
    @property
    def status(self) -> Optional[str]:
        if self.notification_type == NotificationType.EVENT:
            return self.event_status.value if self.event_status else None
        if self.notification_type == NotificationType.RESPOND:
            return self.respond_status.value if self.respond_status else None
        if self.notification_type == NotificationType.GENERAL:
            return self.general_status.value if self.general_status else None
        return None


class NotificationListResponse(BaseModel):
    total: int
    notifications: List[NotificationResponse]

    model_config = ConfigDict(from_attributes=True)


class NotificationStatsResponse(BaseModel):
    total: int
    by_type: Dict[str, int]
    unread_count: int = 0
    responded_count: int = 0
    pending_respond_count: int = 0
    event_read_count: int = 0
    event_unread_count: int = 0
    general_pending_count: int = 0

    model_config = ConfigDict(from_attributes=True)
