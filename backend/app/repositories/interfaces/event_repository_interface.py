"""Event repository contract."""

from abc import abstractmethod
from datetime import datetime
from typing import Dict, List, Optional, Sequence

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP, DEFAULT_UPCOMING_EVENTS_LIMIT
from models.event import Event
from repositories.interfaces.base_repository_interface import BaseRepositoryInterface
from schemas.event import EventCreate, EventOverlapCheck, EventUpdate


class EventRepositoryInterface(BaseRepositoryInterface[Event]):
    @abstractmethod
    def create_event(self, event_data: EventCreate, owner_id: int) -> Event:
        raise NotImplementedError

    @abstractmethod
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
        raise NotImplementedError

    @abstractmethod
    def count_by_owner(
        self,
        owner_id: int,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        *,
        exclusive_end: bool = False,
    ) -> int:
        raise NotImplementedError

    @abstractmethod
    def update_event(self, event: Event, event_update: EventUpdate) -> Event:
        raise NotImplementedError

    @abstractmethod
    def find_overlaps(
        self, owner_id: int, overlap_check: EventOverlapCheck, *, for_update: bool = False
    ) -> List[Event]:
        raise NotImplementedError

    @abstractmethod
    def list_upcoming(
        self, owner_id: int, from_time: datetime, limit: int = DEFAULT_UPCOMING_EVENTS_LIMIT
    ) -> List[Event]:
        raise NotImplementedError

    @abstractmethod
    def get_by_ids(self, event_ids: Sequence[int]) -> Dict[int, Event]:
        raise NotImplementedError

    @abstractmethod
    def list_due_unreminded(
        self, window_start: datetime, window_end: datetime
    ) -> List[Event]:
        raise NotImplementedError

    @abstractmethod
    def find_for_reminder(
        self,
        *,
        title: str,
        owner_id: int,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
    ) -> Optional[Event]:
        raise NotImplementedError

    @abstractmethod
    def list_by_owners_and_titles(
        self, owner_ids: Sequence[int], titles: Sequence[str]
    ) -> List[Event]:
        raise NotImplementedError

    @abstractmethod
    def mark_reminded(self, event: Event, *, commit: bool = True) -> Event:
        raise NotImplementedError

    @abstractmethod
    def claim_reminder(self, event_id: int, *, commit: bool = True) -> bool:
        raise NotImplementedError
