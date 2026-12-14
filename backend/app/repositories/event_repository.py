"""SQLAlchemy implementation of EventRepositoryInterface with UTC normalization & reminder reset."""

from datetime import datetime
from typing import Dict, List, Optional, Sequence

from sqlalchemy import and_, func
from sqlalchemy.orm import Query, Session

from core.constants import (
    DEFAULT_LIMIT,
    DEFAULT_SKIP,
    DEFAULT_UPCOMING_EVENTS_LIMIT,
    MAX_REMINDER_BATCH_SIZE,
)
from models.event import Event
from repositories.base_repository import BaseRepository, clamp_pagination
from repositories.interfaces.event_repository_interface import EventRepositoryInterface
from schemas.event import EventCreate, EventOverlapCheck, EventUpdate
from utils.datetime_utils import to_utc


class EventRepository(BaseRepository[Event], EventRepositoryInterface):
    def __init__(self, db: Session) -> None:
        super().__init__(db, Event)

    def _build_owner_query(
        self,
        owner_id: int,
        *,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        exclusive_end: bool = False,
    ) -> Query:
        query = self.db.query(Event).filter(Event.owner_id == owner_id)
        if start_date is not None:
            query = query.filter(Event.end_time >= to_utc(start_date))
        if end_date is not None:
            end_utc = to_utc(end_date)
            if exclusive_end:
                query = query.filter(Event.start_time < end_utc)
            else:
                query = query.filter(Event.start_time <= end_utc)
        return query

    def create_event(self, event_data: EventCreate, owner_id: int) -> Event:
        data = event_data.model_dump()
        data["start_time"] = to_utc(data["start_time"])
        data["end_time"] = to_utc(data["end_time"])
        db_event = Event(**data, owner_id=owner_id)
        return self.add(db_event, commit=True)

    def list_by_owner(
        self,
        owner_id: int,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        *,
        exclusive_end: bool = False,
    ) -> List[Event]:
        safe_skip, safe_limit = clamp_pagination(skip, limit)
        return (
            self._build_owner_query(
                owner_id,
                start_date=start_date,
                end_date=end_date,
                exclusive_end=exclusive_end,
            )
            .order_by(Event.start_time, Event.id)
            .offset(safe_skip)
            .limit(safe_limit)
            .all()
        )

    def count_by_owner(
        self,
        owner_id: int,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        *,
        exclusive_end: bool = False,
    ) -> int:
        return self._build_owner_query(
            owner_id,
            start_date=start_date,
            end_date=end_date,
            exclusive_end=exclusive_end,
        ).count()

    _UPDATABLE_FIELDS = frozenset(
        {
            "title",
            "description",
            "start_time",
            "end_time",
            "location",
            "reminder_minutes",
            "is_all_day",
            "event_type",
            "color",
        }
    )

    def update_event(self, event: Event, event_update: EventUpdate) -> Event:
        update_data = event_update.model_dump(exclude_unset=True)
        rescheduled = False
        if "start_time" in update_data and update_data["start_time"] is not None:
            update_data["start_time"] = to_utc(update_data["start_time"])
            rescheduled = True
        if "end_time" in update_data and update_data["end_time"] is not None:
            update_data["end_time"] = to_utc(update_data["end_time"])
        if "reminder_minutes" in update_data:
            rescheduled = True

        for field, value in update_data.items():
            if field in self._UPDATABLE_FIELDS:
                setattr(event, field, value)
        if rescheduled:
            event.reminded = False
        self.db.commit()
        self.db.refresh(event)
        return event

    def find_overlaps(
        self, owner_id: int, overlap_check: EventOverlapCheck, *, for_update: bool = False
    ) -> List[Event]:
        start_utc = to_utc(overlap_check.start_time)
        end_utc = to_utc(overlap_check.end_time)
        query = self.db.query(Event).filter(
            Event.owner_id == owner_id,
            and_(
                Event.start_time < end_utc,
                Event.end_time > start_utc,
            ),
        )
        if overlap_check.event_type:
            query = query.filter(
                func.lower(Event.event_type) == overlap_check.event_type.lower()
            )
        if overlap_check.exclude_event_id is not None:
            query = query.filter(Event.id != overlap_check.exclude_event_id)
        if for_update:
            query = query.with_for_update()
        return query.all()

    def list_upcoming(
        self, owner_id: int, from_time: datetime, limit: int = DEFAULT_UPCOMING_EVENTS_LIMIT
    ) -> List[Event]:
        _, safe_limit = clamp_pagination(0, limit)
        return (
            self.db.query(Event)
            .filter(Event.owner_id == owner_id, Event.start_time >= to_utc(from_time))
            .order_by(Event.start_time, Event.id)
            .limit(safe_limit)
            .all()
        )

    def get_by_ids(self, event_ids: Sequence[int]) -> Dict[int, Event]:
        if not event_ids:
            return {}
        rows = self.db.query(Event).filter(Event.id.in_(list(set(event_ids)))).all()
        return {event.id: event for event in rows}

    def list_due_unreminded(
        self, window_start: datetime, window_end: datetime
    ) -> List[Event]:
        return (
            self.db.query(Event)
            .filter(
                Event.reminded.is_(False),
                Event.start_time >= to_utc(window_start),
                Event.start_time <= to_utc(window_end),
            )
            .order_by(Event.start_time, Event.id)
            .limit(MAX_REMINDER_BATCH_SIZE)
            .all()
        )

    def find_for_reminder(
        self,
        *,
        title: str,
        owner_id: int,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
    ) -> Optional[Event]:
        query = self.db.query(Event).filter(
            Event.title == title,
            Event.owner_id == owner_id,
        )
        if start_time is not None:
            query = query.filter(Event.start_time == to_utc(start_time))
        if end_time is not None:
            query = query.filter(Event.end_time == to_utc(end_time))
        return query.order_by(Event.start_time.asc(), Event.id.asc()).first()

    def list_by_owners_and_titles(
        self, owner_ids: Sequence[int], titles: Sequence[str]
    ) -> List[Event]:
        unique_owners = list(set(owner_ids))
        unique_titles = list(set(titles))
        if not unique_owners or not unique_titles:
            return []
        return (
            self.db.query(Event)
            .filter(
                Event.owner_id.in_(unique_owners),
                Event.title.in_(unique_titles),
            )
            .all()
        )

    def mark_reminded(self, event: Event, *, commit: bool = True) -> Event:
        event.reminded = True
        if commit:
            self.db.commit()
            self.db.refresh(event)
        return event

    def claim_reminder(self, event_id: int, *, commit: bool = True) -> bool:
        """Atomically transition event.reminded from False -> True to prevent duplicate reminders."""
        updated = (
            self.db.query(Event)
            .filter(Event.id == event_id, Event.reminded.is_(False))
            .update({Event.reminded: True}, synchronize_session=False)
        )
        if commit:
            self.db.commit()
        return int(updated) > 0
