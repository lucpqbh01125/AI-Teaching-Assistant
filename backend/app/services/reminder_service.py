"""Unified event reminder and in-app notification delivery service (UTC-normalized & idempotent)."""

import logging
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from core.constants import REMINDER_LOOKAHEAD_HOURS
from models.notification import NotificationEventStatus, NotificationType
from repositories.interfaces.event_repository_interface import EventRepositoryInterface
from repositories.interfaces.notification_repository_interface import (
    NotificationRepositoryInterface,
)
from repositories.interfaces.user_repository_interface import UserRepositoryInterface
from schemas.notification import NotificationCreate
from schemas.reminder import ReminderEventData, SendReminderItem
from services.interfaces.reminder_service_interface import ReminderServiceInterface
from utils.datetime_utils import to_utc, utc_now

logger = logging.getLogger(__name__)


def _parse_iso_datetime(raw: Optional[str]) -> Optional[datetime]:
    if not raw:
        return None
    cleaned = raw.strip()
    if cleaned.endswith("Z"):
        cleaned = cleaned[:-1] + "+00:00"
    return to_utc(datetime.fromisoformat(cleaned))


class ReminderService(ReminderServiceInterface):
    def __init__(
        self,
        event_repo: EventRepositoryInterface,
        user_repo: UserRepositoryInterface,
        notification_repo: NotificationRepositoryInterface,
    ) -> None:
        self._event_repo = event_repo
        self._user_repo = user_repo
        self._notification_repo = notification_repo

    def process_event_reminder(
        self, event_data: ReminderEventData
    ) -> List[Dict[str, Any]]:
        """Verify if an event is due for reminder in UTC and mark it as reminded."""
        start_str = event_data.start_time or event_data.Start
        try:
            start_time = _parse_iso_datetime(start_str)
        except ValueError:
            logger.warning("Invalid start_time format in reminder payload: %r", start_str)
            return [{"reminded": False}]

        if start_time is None or event_data.owner_id is None:
            return [{"reminded": False}]

        event = self._event_repo.find_for_reminder(
            title=event_data.title,
            owner_id=event_data.owner_id,
            start_time=start_time,
        )
        if event is None or event.reminded:
            return [{"reminded": False}]

        now_utc = utc_now()
        event_start_utc = to_utc(event.start_time)
        reminder_time = event_start_utc - timedelta(minutes=event.reminder_minutes or 0)

        if reminder_time > now_utc:
            return [{"reminded": False}]
        if (now_utc - reminder_time).total_seconds() / 3600 > REMINDER_LOOKAHEAD_HOURS:
            return [{"reminded": False}]
        if event_start_utc < now_utc:
            return [{"reminded": False}]

        if not self._event_repo.claim_reminder(event.id):
            return [{"reminded": False}]

        return [
            {
                "reminded": True,
                "event_id": event.id,
                "title": event.title,
                "start_time": event_start_utc.isoformat(),
                "description": event.description,
                "Start": event_start_utc.isoformat(),
                "End": to_utc(event.end_time).isoformat() if event.end_time else None,
                "owner_id": str(event.owner_id),
                "reminder_minutes": event.reminder_minutes,
                "message": "Reminder processed successfully",
            }
        ]

    def send_reminders(
        self, items: List[SendReminderItem]
    ) -> List[Dict[str, Any]]:
        """Deliver reminders as idempotent in-app EVENT notifications using batched queries."""
        if not items:
            return []

        owner_ids = [item.owner_id for item in items if item.owner_id is not None]
        users_by_id = self._user_repo.get_by_ids(owner_ids)

        explicit_event_ids = [item.event_id for item in items if item.event_id is not None]
        events_by_id = self._event_repo.get_by_ids(explicit_event_ids)

        # Batch-preload candidate events for items resolved by (owner_id, title) to avoid N+1 queries
        lookup_owner_ids = [
            item.owner_id
            for item in items
            if item.event_id is None and item.owner_id is not None and item.title
        ]
        lookup_titles = [
            item.title
            for item in items
            if item.event_id is None and item.owner_id is not None and item.title
        ]
        candidate_events_by_key: Dict[tuple, List[Any]] = {}
        for ev in self._event_repo.list_by_owners_and_titles(lookup_owner_ids, lookup_titles):
            candidate_events_by_key.setdefault((ev.owner_id, ev.title), []).append(ev)

        # Resolve target event_id for each item first so we can batch-check idempotency
        resolved_entries: List[Dict[str, Any]] = []
        candidate_event_ids: List[int] = []

        for item in items:
            user = users_by_id.get(item.owner_id) if item.owner_id is not None else None
            start_val = item.start_time or item.Start or ""
            event_id: Optional[int] = None

            if user is not None:
                if item.event_id is not None:
                    owned_event = events_by_id.get(item.event_id)
                    if owned_event is not None and owned_event.owner_id == user.id:
                        event_id = owned_event.id
                elif item.title:
                    parsed_start = None
                    try:
                        parsed_start = _parse_iso_datetime(start_val)
                    except ValueError:
                        parsed_start = None
                    matches = candidate_events_by_key.get((user.id, item.title), [])
                    matched_event = None
                    if parsed_start is not None:
                        for cand in matches:
                            if cand.start_time is not None and to_utc(cand.start_time) == parsed_start:
                                matched_event = cand
                                break
                    elif matches:
                        matched_event = matches[0]
                    event_id = matched_event.id if matched_event else None

            if event_id is not None:
                candidate_event_ids.append(event_id)

            resolved_entries.append(
                {
                    "item": item,
                    "user": user,
                    "start_val": start_val,
                    "event_id": event_id,
                }
            )

        existing_pairs = self._notification_repo.get_existing_event_notification_pairs(
            candidate_event_ids
        )

        results: List[Dict[str, Any]] = []
        created_any = False

        for entry in resolved_entries:
            item = entry["item"]
            user = entry["user"]
            start_val = entry["start_val"]
            event_id = entry["event_id"]

            if user is None:
                results.append(
                    {
                        "success": False,
                        "owner_id": item.owner_id,
                        "description": item.description,
                        "start_time": start_val or None,
                        "end_time": item.end_time or item.End,
                    }
                )
                continue

            delivered = False
            if event_id is not None:
                pair = (user.id, event_id)
                if pair in existing_pairs:
                    delivered = True
                else:
                    message_body = f"Time: {start_val}"
                    if item.description:
                        message_body = f"{message_body}\n{item.description}"
                    notif_payload = NotificationCreate(
                        notification_type=NotificationType.EVENT,
                        title=item.title or "Event Reminder",
                        message=message_body,
                        user_id=user.id,
                        event_id=event_id,
                    )
                    self._notification_repo.create_notification(
                        notif_payload,
                        user_id=user.id,
                        event_status=NotificationEventStatus.UNREAD,
                        respond_status=None,
                        general_status=None,
                        commit=False,
                    )
                    existing_pairs.add(pair)
                    created_any = True
                    delivered = True

            results.append(
                {
                    "success": delivered,
                    "description": item.description,
                    "start_time": start_val,
                    "end_time": item.end_time or item.End,
                    "owner_id": user.id,
                    "user_name": user.name,
                }
            )

        if created_any:
            self._notification_repo.commit()

        return results
