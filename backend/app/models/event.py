"""Calendar Event ORM model."""

from sqlalchemy import Boolean, Column, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import relationship

from core.constants import DEFAULT_EVENT_TYPE, DEFAULT_REMINDER_MINUTES
from database.session import Base
from models.mixins import TimestampMixin
from utils.datetime_utils import UTCDateTime


class Event(TimestampMixin, Base):
    __tablename__ = "events"
    __table_args__ = (
        Index("ix_events_owner_time", "owner_id", "start_time", "end_time"),
        Index("ix_events_reminded_start", "reminded", "start_time"),
    )

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    start_time = Column(UTCDateTime(), nullable=False, index=True)
    end_time = Column(UTCDateTime(), nullable=False, index=True)
    location = Column(String(255), nullable=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    event_type = Column(String(50), nullable=True, index=True, default=DEFAULT_EVENT_TYPE)
    color = Column(String(32), nullable=True)
    reminder_minutes = Column(Integer, default=DEFAULT_REMINDER_MINUTES, nullable=False)
    is_all_day = Column(Boolean, default=False, nullable=False)
    reminded = Column(Boolean, default=False, nullable=False)

    owner = relationship("User", back_populates="events")
    notifications = relationship("Notification", back_populates="event", cascade="all, delete-orphan")
