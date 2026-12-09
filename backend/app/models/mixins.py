"""Reusable SQLAlchemy mixins for UTC timestamps and soft-delete fields."""

from sqlalchemy import Boolean, Column

from utils.datetime_utils import UTCDateTime, utc_now


class TimestampMixin:
    """Adds timezone-aware UTC created_at and updated_at columns."""

    created_at = Column(UTCDateTime(), default=utc_now, nullable=False)
    updated_at = Column(
        UTCDateTime(),
        default=utc_now,
        onupdate=utc_now,
        nullable=False,
    )


class SoftDeleteMixin:
    """Adds is_deleted and deleted_at columns for recycle bin support."""

    is_deleted = Column(Boolean, default=False, nullable=False, index=True)
    deleted_at = Column(UTCDateTime(), nullable=True, index=True)
