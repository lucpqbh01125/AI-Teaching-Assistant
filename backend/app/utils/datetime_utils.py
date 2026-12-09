"""Centralized timezone-aware UTC datetime utilities and SQLAlchemy UTCDateTime column type."""

from datetime import datetime, timedelta, timezone
from typing import Optional, Tuple

from sqlalchemy import DateTime
from sqlalchemy.types import TypeDecorator


def utc_now() -> datetime:
    """Return current timezone-aware UTC datetime."""
    return datetime.now(timezone.utc)


def to_utc(dt: datetime) -> datetime:
    """Normalize a naive or aware datetime into timezone-aware UTC."""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def is_future(dt: Optional[datetime], reference: Optional[datetime] = None) -> bool:
    """Safely compare a datetime against UTC now (or reference) without tz mismatch."""
    if dt is None:
        return False
    ref = to_utc(reference) if reference is not None else utc_now()
    return to_utc(dt) > ref


def utc_day_bounds(reference: Optional[datetime] = None) -> Tuple[datetime, datetime]:
    """
    Return half-open UTC day bounds [day_start, next_day_start).
    Avoids microsecond=999999 rounding up to next day on MySQL DATETIME(0) columns.
    """
    ref = to_utc(reference) if reference is not None else utc_now()
    day_start = ref.replace(hour=0, minute=0, second=0, microsecond=0)
    return day_start, day_start + timedelta(days=1)


class UTCDateTime(TypeDecorator):
    """
    SQLAlchemy DateTime wrapper that always persists UTC and re-attaches `timezone.utc` on read.
    Prevents ±7h timezone shifts on MySQL and SQLite where DateTime(timezone=True) returns naive values.
    """

    impl = DateTime(timezone=True)
    cache_ok = True

    def process_bind_param(self, value: Optional[datetime], dialect):
        if value is None:
            return None
        return to_utc(value)

    def process_result_value(self, value: Optional[datetime], dialect):
        if value is None:
            return None
        return to_utc(value)
