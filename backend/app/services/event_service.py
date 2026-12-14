"""Calendar event business logic with safe UTC partial updates and overlap checks."""

from datetime import datetime
from typing import Any, Dict, List, Optional

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP, DEFAULT_UPCOMING_EVENTS_LIMIT
from core.exceptions import BadRequestError, ConflictError, ensure_owned_resource
from models.event import Event
from repositories.interfaces.event_repository_interface import EventRepositoryInterface
from schemas.event import (
    EventCreate,
    EventListResponse,
    EventOverlapCheck,
    EventResponse,
    EventUpdate,
)
from services.interfaces.event_service_interface import EventServiceInterface
from utils.datetime_utils import to_utc, utc_day_bounds, utc_now


class EventService(EventServiceInterface):
    def __init__(self, event_repo: EventRepositoryInterface) -> None:
        self._event_repo = event_repo

    def _get_owned_event(self, event_id: int, owner_id: int) -> Event:
        db_event = self._event_repo.get_by_id(event_id)
        return ensure_owned_resource(db_event, owner_id, resource_name="Event")

    def _ensure_no_overlap(
        self,
        owner_id: int,
        *,
        start_time: datetime,
        end_time: datetime,
        event_type: Optional[str],
        exclude_event_id: Optional[int] = None,
    ) -> None:
        start_utc = to_utc(start_time)
        end_utc = to_utc(end_time)
        if end_utc <= start_utc:
            raise BadRequestError("End time must be after start time")

        overlap_check = EventOverlapCheck(
            start_time=start_utc,
            end_time=end_utc,
            event_type=event_type,
            exclude_event_id=exclude_event_id,
        )
        conflicts = self._event_repo.find_overlaps(
            owner_id, overlap_check, for_update=True
        )
        if conflicts:
            first = conflicts[0]
            raise ConflictError(
                f"Event conflicts with '{first.title}' "
                f"({first.start_time} to {first.end_time})"
            )

    def create_event(self, event_data: EventCreate, owner_id: int) -> EventResponse:
        self._ensure_no_overlap(
            owner_id,
            start_time=event_data.start_time,
            end_time=event_data.end_time,
            event_type=event_data.event_type,
        )
        db_event = self._event_repo.create_event(event_data, owner_id)
        return EventResponse.model_validate(db_event)

    def list_events(
        self,
        owner_id: int,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> EventListResponse:
        events = self._event_repo.list_by_owner(
            owner_id, skip, limit, start_date, end_date
        )
        total = self._event_repo.count_by_owner(owner_id, start_date, end_date)
        return EventListResponse(
            total=total,
            items=[EventResponse.model_validate(event) for event in events],
        )

    def list_today_events(self, owner_id: int) -> EventListResponse:
        start_of_day, next_day_start = utc_day_bounds()
        events = self._event_repo.list_by_owner(
            owner_id,
            DEFAULT_SKIP,
            DEFAULT_LIMIT,
            start_of_day,
            next_day_start,
            exclusive_end=True,
        )
        total = self._event_repo.count_by_owner(
            owner_id, start_of_day, next_day_start, exclusive_end=True
        )
        return EventListResponse(
            total=total,
            items=[EventResponse.model_validate(event) for event in events],
        )

    def get_event(self, event_id: int, owner_id: int) -> EventResponse:
        db_event = self._get_owned_event(event_id, owner_id)
        return EventResponse.model_validate(db_event)

    def update_event(
        self,
        event_id: int,
        event_update: EventUpdate,
        owner_id: int,
    ) -> EventResponse:
        db_event = self._get_owned_event(event_id, owner_id)

        if (
            event_update.start_time is not None
            or event_update.end_time is not None
            or event_update.event_type is not None
        ):
            new_start = (
                event_update.start_time
                if event_update.start_time is not None
                else db_event.start_time
            )
            new_end = (
                event_update.end_time
                if event_update.end_time is not None
                else db_event.end_time
            )
            new_type = (
                event_update.event_type
                if event_update.event_type is not None
                else db_event.event_type
            )
            self._ensure_no_overlap(
                owner_id,
                start_time=new_start,
                end_time=new_end,
                event_type=new_type,
                exclude_event_id=event_id,
            )

        updated = self._event_repo.update_event(db_event, event_update)
        return EventResponse.model_validate(updated)

    def delete_event(self, event_id: int, owner_id: int) -> Dict[str, Any]:
        db_event = self._get_owned_event(event_id, owner_id)
        title = db_event.title
        self._event_repo.delete(db_event)
        return {
            "message": f"Event '{title}' deleted successfully",
            "event_id": event_id,
            "deleted_at": utc_now().isoformat(),
        }

    def check_event_overlap(
        self,
        owner_id: int,
        overlap_check: EventOverlapCheck,
    ) -> List[EventResponse]:
        conflicts = self._event_repo.find_overlaps(
            owner_id, overlap_check, for_update=False
        )
        return [EventResponse.model_validate(event) for event in conflicts]

    def list_upcoming_events(
        self, owner_id: int, limit: int = DEFAULT_UPCOMING_EVENTS_LIMIT
    ) -> List[EventResponse]:
        upcoming = self._event_repo.list_upcoming(owner_id, utc_now(), limit)
        return [EventResponse.model_validate(event) for event in upcoming]
