"""SQLAlchemy implementation of EventRepositoryInterface with UTC normalization & reminder reset."""

from datetime import datetime
from typing import List, Optional

from sqlalchemy import and_, func
from sqlalchemy.orm import Query, Session

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP
from models.event import Event
from repositories.base_repository import BaseRepository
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
    ) -> Query:
        query = self.db.query(Event).filter(Event.owner_id == owner_id)
        if start_date is not None:
            query = query.filter(Event.end_time >= to_utc(start_date))
        if end_date is not None:
            query = query.filter(Event.start_time <= to_utc(end_date))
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
    ) -> List[Event]:
        return (
            self._build_owner_query(owner_id, start_date=start_date, end_date=end_date)
            .order_by(Event.start_time)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def count_by_owner(
        self,
        owner_id: int,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> int:
        return self._build_owner_query(
            owner_id, start_date=start_date, end_date=end_date
        ).count()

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
            setattr(event, field, value)
        if rescheduled:
            event.reminded = False
        self.db.commit()
        self.db.refresh(event)
        return event

    def find_overlaps(
        self, owner_id: int, overlap_check: EventOverlapCheck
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
        return query.all()

    def list_upcoming(
        self, owner_id: int, from_time: datetime, limit: int = 10
    ) -> List[Event]:
        return (
            self.db.query(Event)
            .filter(Event.owner_id == owner_id, Event.start_time >= to_utc(from_time))
            .order_by(Event.start_time)
            .limit(limit)
            .all()
        )

    def find_for_reminder(
        self,
        *,
        title: str,
        owner_id: Optional[int] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
    ) -> Optional[Event]:
        query = self.db.query(Event).filter(Event.title == title)
        if owner_id is not None:
            query = query.filter(Event.owner_id == owner_id)
        if start_time is not None:
            query = query.filter(Event.start_time == to_utc(start_time))
        if end_time is not None:
            query = query.filter(Event.end_time == to_utc(end_time))
        return query.first()

    def mark_reminded(self, event: Event, *, commit: bool = True) -> Event:
        event.reminded = True
        if commit:
            self.db.commit()
            self.db.refresh(event)
        return event
