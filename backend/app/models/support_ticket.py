"""Support ticket ORM model for Help Center submissions."""

from sqlalchemy import Column, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from core.constants import SUPPORT_DEFAULT_CATEGORY, SUPPORT_DEFAULT_STATUS
from database.session import Base
from models.mixins import TimestampMixin


class SupportTicket(TimestampMixin, Base):
    __tablename__ = "support_tickets"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    subject = Column(String(255), nullable=False)
    category = Column(String(64), nullable=False, default=SUPPORT_DEFAULT_CATEGORY)
    message = Column(Text, nullable=False)
    status = Column(String(32), nullable=False, default=SUPPORT_DEFAULT_STATUS)

    user = relationship("User", back_populates="support_tickets")
