"""SQLAlchemy implementation of EventRepositoryInterface."""

from datetime import datetime
from typing import List, Optional

from sqlalchemy import and_
from sqlalchemy.orm import Query, Session

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP
from models.event import Event
from repositories.base_repository import BaseRepository
from repositories.interfaces.event_repository_interface import EventRepositoryInterface
from schemas.event import EventCreate, EventOverlapCheck, EventUpdate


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
            query = query.filter(Event.end_time >= start_date)
        if end_date is not None:
            query = query.filter(Event.start_time <= end_date)
        return query

    def create_event(self, event_data: EventCreate, owner_id: int) -> Event:
        db_event = Event(**event_data.model_dump(), owner_id=owner_id)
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
        for field, value in event_update.model_dump(exclude_unset=True).items():
            setattr(event, field, value)
        self.db.commit()
        self.db.refresh(event)
        return event

    def find_overlaps(
        self, owner_id: int, overlap_check: EventOverlapCheck
    ) -> List[Event]:
        query = self.db.query(Event).filter(
            Event.owner_id == owner_id,
            and_(
                Event.start_time < overlap_check.end_time,
                Event.end_time > overlap_check.start_time,
            ),
        )
        if overlap_check.event_type:
            query = query.filter(Event.event_type == overlap_check.event_type)
        if overlap_check.exclude_event_id is not None:
            query = query.filter(Event.id != overlap_check.exclude_event_id)
        return query.all()

    def list_upcoming(
        self, owner_id: int, from_time: datetime, limit: int = 10
    ) -> List[Event]:
        return (
            self.db.query(Event)
            .filter(Event.owner_id == owner_id, Event.start_time >= from_time)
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
            query = query.filter(Event.start_time == start_time)
        if end_time is not None:
            query = query.filter(Event.end_time == end_time)
        return query.first()

    def mark_reminded(self, event: Event, *, commit: bool = True) -> Event:
        event.reminded = True
        if commit:
            self.db.commit()
            self.db.refresh(event)
        return event
