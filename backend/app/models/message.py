"""Message ORM model with strict owner_id isolation."""

from sqlalchemy import Column, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import relationship

from database.session import Base
from models.mixins import TimestampMixin


class Message(TimestampMixin, Base):
    __tablename__ = "messages"
    __table_args__ = (
        Index("ix_messages_owner_thread_created", "owner_id", "threadId", "created_at"),
    )

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    threadId = Column(String(255), nullable=False, index=True)
    content = Column(Text, nullable=False)
    dName = Column(String(255), nullable=True)

    owner = relationship("User", back_populates="messages")
