"""Message ORM model."""

from sqlalchemy import Column, Integer, String, Text

from database.session import Base
from models.mixins import TimestampMixin


class Message(TimestampMixin, Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    threadId = Column(String(255), nullable=False, index=True)
    content = Column(Text, nullable=False)
    dName = Column(String(255), nullable=True)
