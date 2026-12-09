"""Background scheduler for due event reminders and scheduled GENERAL notifications."""

import logging
from datetime import timedelta
from typing import Optional

from apscheduler.schedulers.background import BackgroundScheduler

from core.config import settings
from database.session import SessionLocal
from models.event import Event
from models.notification import (
    Notification,
    NotificationEventStatus,
    NotificationGeneralStatus,
    NotificationType,
)
from utils.datetime_utils import to_utc, utc_now

logger = logging.getLogger(__name__)

_scheduler: Optional[BackgroundScheduler] = None


def process_due_reminders_and_notifications() -> int:
    """
    Scan and dispatch:
    1. Upcoming events whose reminder window has arrived (reminded=False -> True + EVENT notification).
    2. Scheduled GENERAL notifications whose scheduled_at <= utc_now() (PENDING -> SENT).
    Returns number of processed items.
    """
    processed = 0
    db = SessionLocal()
    try:
        now = utc_now()
        window_end = now + timedelta(days=1)

        # 1. Due event reminders
        candidate_events = (
            db.query(Event)
            .filter(
                Event.reminded.is_(False),
                Event.start_time >= now,
                Event.start_time <= window_end,
            )
            .all()
        )
        for event in candidate_events:
            event_start = to_utc(event.start_time)
            remind_at = event_start - timedelta(minutes=event.reminder_minutes or 0)
            if remind_at <= now <= event_start:
                event.reminded = True
                exists = (
                    db.query(Notification.id)
                    .filter(
                        Notification.user_id == event.owner_id,
                        Notification.event_id == event.id,
                        Notification.notification_type == NotificationType.EVENT,
                    )
                    .first()
                )
                if not exists:
                    msg_parts = [f"Starts at {event_start.strftime('%Y-%m-%d %H:%M UTC')}"]
                    if event.location:
                        msg_parts.append(f"Location: {event.location}")
                    if event.description:
                        msg_parts.append(event.description)
                    db.add(
                        Notification(
                            notification_type=NotificationType.EVENT,
                            title=event.title,
                            message="\n".join(msg_parts),
                            user_id=event.owner_id,
                            event_id=event.id,
                            event_status=NotificationEventStatus.UNREAD,
                        )
                    )
                processed += 1

        # 2. Due scheduled GENERAL notifications
        due_general = (
            db.query(Notification)
            .filter(
                Notification.notification_type == NotificationType.GENERAL,
                Notification.general_status == NotificationGeneralStatus.PENDING,
                Notification.scheduled_at.isnot(None),
                Notification.scheduled_at <= now,
            )
            .all()
        )
        for notif in due_general:
            notif.general_status = NotificationGeneralStatus.SENT
            notif.updated_at = now
            processed += 1

        if processed > 0:
            db.commit()
            logger.info("Scheduler processed %d reminders/notifications", processed)
    except Exception:
        db.rollback()
        logger.exception("Error during scheduled reminder/notification sweep")
    finally:
        db.close()
    return processed


def start_scheduler() -> None:
    global _scheduler
    if not settings.SCHEDULER_ENABLED:
        logger.info("Background scheduler disabled via configuration")
        return
    if _scheduler is not None and _scheduler.running:
        return
    _scheduler = BackgroundScheduler(timezone="UTC")
    _scheduler.add_job(
        process_due_reminders_and_notifications,
        trigger="interval",
        seconds=max(settings.REMINDER_POLL_INTERVAL_SECONDS, 15),
        id="due_reminders_and_notifications",
        replace_existing=True,
        max_instances=1,
    )
    _scheduler.start()
    logger.info(
        "Background scheduler started (poll interval=%ds)",
        settings.REMINDER_POLL_INTERVAL_SECONDS,
    )


def stop_scheduler() -> None:
    global _scheduler
    if _scheduler is not None and _scheduler.running:
        _scheduler.shutdown(wait=False)
        logger.info("Background scheduler stopped")
    _scheduler = None
