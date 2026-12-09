"""Notification ORM model and type/status enums using lowercase values."""

import enum

from sqlalchemy import Column, DateTime, Enum, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import relationship

from database.session import Base
from models.mixins import TimestampMixin


def _enum_values(enum_cls):
    return [member.value for member in enum_cls]


class NotificationType(str, enum.Enum):
    EVENT = "event"
    RESPOND = "respond"
    GENERAL = "general"


class NotificationEventStatus(str, enum.Enum):
    UNREAD = "unread"
    READ = "read"


class NotificationRespondStatus(str, enum.Enum):
    PENDING_RESPONSE = "pending_response"
    RESPONDED = "responded"


class NotificationGeneralStatus(str, enum.Enum):
    PENDING = "pending"
    SENT = "sent"
    READ = "read"


class Notification(TimestampMixin, Base):
    __tablename__ = "notifications"
    __table_args__ = (
        Index("ix_notifications_user_type_created", "user_id", "notification_type", "created_at"),
    )

    id = Column(Integer, primary_key=True, index=True)
    notification_type = Column(
        Enum(NotificationType, values_callable=_enum_values, native_enum=False, length=32),
        nullable=False,
        index=True,
    )
    title = Column(String(255), nullable=False, index=True)
    message = Column(Text, nullable=False)
    event_status = Column(
        Enum(NotificationEventStatus, values_callable=_enum_values, native_enum=False, length=32),
        nullable=True,
        index=True,
    )
    respond_status = Column(
        Enum(NotificationRespondStatus, values_callable=_enum_values, native_enum=False, length=32),
        nullable=True,
        index=True,
    )
    general_status = Column(
        Enum(NotificationGeneralStatus, values_callable=_enum_values, native_enum=False, length=32),
        nullable=True,
        index=True,
    )
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=True, default=None, index=True)
    scheduled_at = Column(DateTime(timezone=True), nullable=True, default=None)

    user = relationship("User", back_populates="notifications")
    event = relationship("Event", back_populates="notifications")
