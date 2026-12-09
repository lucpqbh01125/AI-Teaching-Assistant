"""Background scheduler for due event reminders and scheduled GENERAL notifications."""

import logging
import uuid
from datetime import timedelta
from typing import Optional

from apscheduler.schedulers.background import BackgroundScheduler

from cache.redis_client import delete_if_value_matches, set_if_absent
from core.config import settings
from core.constants import (
    REMINDER_LOOKAHEAD_HOURS,
    SCHEDULER_LOCK_KEY,
    SCHEDULER_LOCK_TTL_SECONDS,
)
from database.session import SessionLocal
from models.notification import (
    NotificationEventStatus,
    NotificationType,
)
from repositories.event_repository import EventRepository
from repositories.notification_repository import NotificationRepository
from schemas.notification import NotificationCreate
from utils.datetime_utils import to_utc, utc_now

logger = logging.getLogger(__name__)

_scheduler: Optional[BackgroundScheduler] = None


def process_due_reminders_and_notifications() -> int:
    """
    Scan and dispatch using a distributed lock (multi-worker safe) and batched repository queries:
    1. Upcoming events whose reminder window has arrived (reminded=False -> True + EVENT notification).
    2. Scheduled GENERAL notifications whose scheduled_at <= utc_now() (PENDING -> SENT).
    Returns number of processed items.
    """
    lock_token = uuid.uuid4().hex
    if not set_if_absent(SCHEDULER_LOCK_KEY, lock_token, ttl=SCHEDULER_LOCK_TTL_SECONDS):
        logger.debug("Skipping scheduler tick; another worker holds %s", SCHEDULER_LOCK_KEY)
        return 0

    processed = 0
    db = SessionLocal()
    try:
        event_repo = EventRepository(db)
        notification_repo = NotificationRepository(db)

        now = utc_now()
        window_end = now + timedelta(hours=REMINDER_LOOKAHEAD_HOURS)

        # 1. Due event reminders (batched existence check prevents N+1 queries)
        candidate_events = event_repo.list_due_unreminded(now, window_end)
        due_events = []
        for event in candidate_events:
            event_start = to_utc(event.start_time)
            remind_at = event_start - timedelta(minutes=event.reminder_minutes or 0)
            if remind_at <= now <= event_start:
                due_events.append((event, event_start))

        existing_pairs = notification_repo.get_existing_event_notification_pairs(
            [ev.id for ev, _ in due_events]
        )

        for event, event_start in due_events:
            if not event_repo.claim_reminder(event.id, commit=False):
                continue
            pair = (event.owner_id, event.id)
            if pair not in existing_pairs:
                msg_parts = [f"Starts at {event_start.strftime('%Y-%m-%d %H:%M UTC')}"]
                if event.location:
                    msg_parts.append(f"Location: {event.location}")
                if event.description:
                    msg_parts.append(event.description)
                notif_payload = NotificationCreate(
                    notification_type=NotificationType.EVENT,
                    title=event.title,
                    message="\n".join(msg_parts),
                    user_id=event.owner_id,
                    event_id=event.id,
                )
                notification_repo.create_notification(
                    notif_payload,
                    user_id=event.owner_id,
                    event_status=NotificationEventStatus.UNREAD,
                    respond_status=None,
                    general_status=None,
                    commit=False,
                )
                existing_pairs.add(pair)
            processed += 1

        # 2. Due scheduled GENERAL notifications (single bulk repository update)
        processed += notification_repo.mark_due_scheduled_general_sent(now, commit=False)

        if processed > 0:
            notification_repo.commit()
            logger.info("Scheduler processed %d reminders/notifications", processed)
    except Exception:
        db.rollback()
        processed = 0
        logger.exception("Error during scheduled reminder/notification sweep")
    finally:
        db.close()
        delete_if_value_matches(SCHEDULER_LOCK_KEY, lock_token)
    return processed


def start_scheduler() -> None:
    global _scheduler
    if not settings.SCHEDULER_ENABLED:
        logger.info("Background scheduler disabled via configuration")
        return
    if _scheduler is not None and _scheduler.running:
        return
    poll_interval = max(settings.REMINDER_POLL_INTERVAL_SECONDS, 15)
    _scheduler = BackgroundScheduler(timezone="UTC")
    _scheduler.add_job(
        process_due_reminders_and_notifications,
        trigger="interval",
        seconds=poll_interval,
        id="due_reminders_and_notifications",
        replace_existing=True,
        max_instances=1,
    )
    _scheduler.start()
    logger.info("Background scheduler started (poll interval=%ds)", poll_interval)


def stop_scheduler(*, wait: bool = True) -> None:
    global _scheduler
    if _scheduler is not None and _scheduler.running:
        _scheduler.shutdown(wait=wait)
        logger.info("Background scheduler stopped")
    _scheduler = None
