"""Calendar event service contract."""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Dict, List, Optional

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP
from schemas.event import (
    EventCreate,
    EventListResponse,
    EventOverlapCheck,
    EventResponse,
    EventUpdate,
)


class EventServiceInterface(ABC):
    @abstractmethod
    def create_event(self, event_data: EventCreate, owner_id: int) -> EventResponse:
        raise NotImplementedError

    @abstractmethod
    def list_events(
        self,
        owner_id: int,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> EventListResponse:
        raise NotImplementedError

    @abstractmethod
    def list_today_events(self, owner_id: int) -> EventListResponse:
        raise NotImplementedError

    @abstractmethod
    def get_event(self, event_id: int, owner_id: int) -> EventResponse:
        raise NotImplementedError

    @abstractmethod
    def update_event(
        self,
        event_id: int,
        event_update: EventUpdate,
        owner_id: int,
    ) -> EventResponse:
        raise NotImplementedError

    @abstractmethod
    def delete_event(self, event_id: int, owner_id: int) -> Dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def check_event_overlap(
        self,
        owner_id: int,
        overlap_check: EventOverlapCheck,
    ) -> List[EventResponse]:
        raise NotImplementedError

    @abstractmethod
    def list_upcoming_events(
        self, owner_id: int, limit: int = 10
    ) -> List[EventResponse]:
        raise NotImplementedError
