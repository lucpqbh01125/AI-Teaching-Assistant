"""SQLAlchemy implementation of StatsRepositoryInterface with accurate unread counting."""

from datetime import datetime
from typing import Dict, List, Optional, Tuple

from sqlalchemy import and_, case, func, or_
from sqlalchemy.orm import Session

from models.document import Document, DocumentStatus
from models.event import Event
from models.notification import (
    Notification,
    NotificationEventStatus,
    NotificationGeneralStatus,
    NotificationRespondStatus,
    NotificationType,
)
from repositories.interfaces.stats_repository_interface import StatsRepositoryInterface
from utils.datetime_utils import to_utc


class StatsRepository(StatsRepositoryInterface):
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_overview_counts(
        self,
        owner_id: int,
        *,
        now: datetime,
        today_start: datetime,
        today_end: datetime,
        week_ago: datetime,
        two_weeks_ago: datetime,
    ) -> Dict[str, int]:
        now_utc = to_utc(now)
        today_start_utc = to_utc(today_start)
        today_end_utc = to_utc(today_end)
        week_ago_utc = to_utc(week_ago)
        two_weeks_ago_utc = to_utc(two_weeks_ago)

        doc_row = (
            self.db.query(
                func.count(Document.id),
                func.coalesce(
                    func.sum(case((Document.created_at >= week_ago_utc, 1), else_=0)), 0
                ),
                func.coalesce(
                    func.sum(
                        case(
                            (
                                and_(
                                    Document.created_at >= two_weeks_ago_utc,
                                    Document.created_at < week_ago_utc,
                                ),
                                1,
                            ),
                            else_=0,
                        )
                    ),
                    0,
                ),
                func.coalesce(
                    func.sum(
                        case((Document.status == DocumentStatus.READY.value, 1), else_=0)
                    ),
                    0,
                ),
            )
            .filter(Document.owner_id == owner_id, Document.is_deleted.is_(False))
            .one()
        )

        event_row = (
            self.db.query(
                func.count(Event.id),
                func.coalesce(
                    func.sum(
                        case(
                            (
                                and_(
                                    Event.end_time >= today_start_utc,
                                    Event.start_time < today_end_utc,
                                ),
                                1,
                            ),
                            else_=0,
                        )
                    ),
                    0,
                ),
                func.coalesce(func.sum(case((Event.start_time >= now_utc, 1), else_=0)), 0),
            )
            .filter(Event.owner_id == owner_id)
            .one()
        )

        unread_condition = or_(
            and_(
                Notification.notification_type == NotificationType.EVENT,
                Notification.event_status == NotificationEventStatus.UNREAD,
            ),
            and_(
                Notification.notification_type == NotificationType.RESPOND,
                Notification.respond_status == NotificationRespondStatus.PENDING_RESPONSE,
            ),
            and_(
                Notification.notification_type == NotificationType.GENERAL,
                Notification.general_status.in_(
                    [NotificationGeneralStatus.PENDING, NotificationGeneralStatus.SENT]
                ),
            ),
        )

        notif_row = (
            self.db.query(
                func.count(Notification.id),
                func.coalesce(
                    func.sum(case((unread_condition, 1), else_=0)),
                    0,
                ),
            )
            .filter(Notification.user_id == owner_id)
            .one()
        )

        return {
            "documents": int(doc_row[0] or 0),
            "documents_this_week": int(doc_row[1] or 0),
            "documents_last_week": int(doc_row[2] or 0),
            "ready_documents": int(doc_row[3] or 0),
            "events": int(event_row[0] or 0),
            "events_today": int(event_row[1] or 0),
            "upcoming_events": int(event_row[2] or 0),
            "notifications": int(notif_row[0] or 0),
            "unread_notifications": int(notif_row[1] or 0),
        }

    def get_document_timestamps_since(
        self, owner_id: int, since: datetime, *, until: Optional[datetime] = None
    ) -> List[datetime]:
        query = self.db.query(Document.created_at).filter(
            Document.owner_id == owner_id,
            Document.is_deleted.is_(False),
            Document.created_at >= to_utc(since),
        )
        if until is not None:
            query = query.filter(Document.created_at <= to_utc(until))
        return [row[0] for row in query.all() if row[0] is not None]

    def get_event_timestamps_since(
        self, owner_id: int, since: datetime, *, until: Optional[datetime] = None
    ) -> List[datetime]:
        query = self.db.query(Event.start_time).filter(
            Event.owner_id == owner_id,
            Event.start_time >= to_utc(since),
        )
        if until is not None:
            query = query.filter(Event.start_time <= to_utc(until))
        return [row[0] for row in query.all() if row[0] is not None]

    def get_activity_counts_since(
        self, owner_id: int, since: datetime
    ) -> Tuple[int, int, int]:
        since_utc = to_utc(since)
        new_documents = (
            self.db.query(func.count(Document.id))
            .filter(
                Document.owner_id == owner_id,
                Document.is_deleted.is_(False),
                Document.created_at >= since_utc,
            )
            .scalar()
            or 0
        )
        new_events = (
            self.db.query(func.count(Event.id))
            .filter(Event.owner_id == owner_id, Event.created_at >= since_utc)
            .scalar()
            or 0
        )
        new_notifications = (
            self.db.query(func.count(Notification.id))
            .filter(Notification.user_id == owner_id, Notification.created_at >= since_utc)
            .scalar()
            or 0
        )
        return int(new_documents), int(new_events), int(new_notifications)
