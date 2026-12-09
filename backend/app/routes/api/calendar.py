"""Calendar event routes."""

from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, Path, Query

from core.constants import DEFAULT_UPCOMING_EVENTS_LIMIT, MAX_UPCOMING_EVENTS_LIMIT
from dependencies.deps import PaginationParams, get_current_user, get_pagination
from dependencies.services import get_event_service
from models.user import User
from schemas.event import (
    EventCreate,
    EventListResponse,
    EventOverlapCheck,
    EventResponse,
    EventUpdate,
)
from services.interfaces import EventServiceInterface

router = APIRouter()


@router.post("/events", response_model=EventResponse)
def create_event(
    event_data: EventCreate,
    event_service: EventServiceInterface = Depends(get_event_service),
    current_user: User = Depends(get_current_user),
):
    return event_service.create_event(event_data, current_user.id)


@router.get("/events", response_model=EventListResponse)
def get_events(
    pagination: PaginationParams = Depends(get_pagination),
    start: Optional[datetime] = Query(default=None),
    end: Optional[datetime] = Query(default=None),
    event_service: EventServiceInterface = Depends(get_event_service),
    current_user: User = Depends(get_current_user),
):
    return event_service.list_events(
        current_user.id, pagination.skip, pagination.limit, start, end
    )


@router.get("/events/upcoming", response_model=List[EventResponse])
def get_upcoming_events(
    limit: int = Query(default=DEFAULT_UPCOMING_EVENTS_LIMIT, ge=1, le=MAX_UPCOMING_EVENTS_LIMIT),
    event_service: EventServiceInterface = Depends(get_event_service),
    current_user: User = Depends(get_current_user),
):
    return event_service.list_upcoming_events(current_user.id, limit)


@router.get("/events/today", response_model=List[EventResponse])
def get_today_events(
    event_service: EventServiceInterface = Depends(get_event_service),
    current_user: User = Depends(get_current_user),
):
    return event_service.list_today_events(current_user.id).items


@router.post("/events/check-overlap", response_model=List[EventResponse])
def check_event_overlap(
    overlap_check: EventOverlapCheck,
    event_service: EventServiceInterface = Depends(get_event_service),
    current_user: User = Depends(get_current_user),
):
    return event_service.check_event_overlap(current_user.id, overlap_check)


@router.get("/events/{event_id}", response_model=EventResponse)
def get_event(
    event_id: int = Path(..., gt=0),
    event_service: EventServiceInterface = Depends(get_event_service),
    current_user: User = Depends(get_current_user),
):
    return event_service.get_event(event_id, current_user.id)


@router.put("/events/{event_id}", response_model=EventResponse)
def update_event(
    event_update: EventUpdate,
    event_id: int = Path(..., gt=0),
    event_service: EventServiceInterface = Depends(get_event_service),
    current_user: User = Depends(get_current_user),
):
    return event_service.update_event(event_id, event_update, current_user.id)


@router.delete("/events/{event_id}")
def delete_event(
    event_id: int = Path(..., gt=0),
    event_service: EventServiceInterface = Depends(get_event_service),
    current_user: User = Depends(get_current_user),
):
    return event_service.delete_event(event_id, current_user.id)
