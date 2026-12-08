"""Reusable SQLAlchemy mixins for timestamps and soft-delete fields."""

from sqlalchemy import Boolean, Column, DateTime, func


class TimestampMixin:
    """Adds timezone-aware created_at and updated_at columns."""

    created_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class SoftDeleteMixin:
    """Adds is_deleted and deleted_at columns for recycle bin support."""

    is_deleted = Column(Boolean, default=False, nullable=False, index=True)
    deleted_at = Column(DateTime(timezone=True), nullable=True)
