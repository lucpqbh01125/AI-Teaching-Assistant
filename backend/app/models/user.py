"""User ORM model with persisted profile metadata and notification/UI preferences."""

from sqlalchemy import JSON, Boolean, Column, Integer, String, Text
from sqlalchemy.orm import relationship

from core.constants import DEFAULT_USER_PREFERENCES, DEFAULT_USER_ROLE
from database.session import Base
from models.mixins import TimestampMixin


class User(TimestampMixin, Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(64), nullable=False, index=True)
    email = Column(String(120), nullable=False, unique=True, index=True)
    hashed_password = Column(String(256), nullable=False)
    is_admin = Column(Boolean, default=False, nullable=False)
    token_version = Column(Integer, default=1, nullable=False)
    role = Column(String(64), nullable=True, default=DEFAULT_USER_ROLE)
    phone = Column(String(32), nullable=True)
    department = Column(String(128), nullable=True)
    institution = Column(String(128), nullable=True)
    bio = Column(Text, nullable=True)
    preferences = Column(JSON, nullable=False, default=lambda: dict(DEFAULT_USER_PREFERENCES))

    documents = relationship("Document", back_populates="owner", cascade="all, delete-orphan")
    events = relationship("Event", back_populates="owner", cascade="all, delete-orphan")
    folders = relationship("Folder", back_populates="owner", cascade="all, delete-orphan")
    templates = relationship("Template", back_populates="owner", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")
    messages = relationship("Message", back_populates="owner", cascade="all, delete-orphan")
    support_tickets = relationship(
        "SupportTicket", back_populates="user", cascade="all, delete-orphan"
    )
