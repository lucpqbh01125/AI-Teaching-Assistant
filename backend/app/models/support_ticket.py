"""Support ticket ORM model for Help Center submissions."""

from sqlalchemy import Column, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from database.session import Base
from models.mixins import TimestampMixin


class SupportTicket(TimestampMixin, Base):
    __tablename__ = "support_tickets"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    subject = Column(String(255), nullable=False)
    category = Column(String(64), nullable=False, default="general")
    message = Column(Text, nullable=False)
    status = Column(String(32), nullable=False, default="open")

    user = relationship("User", back_populates="support_tickets")
