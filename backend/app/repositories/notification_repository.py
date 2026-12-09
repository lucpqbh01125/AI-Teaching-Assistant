"""SQLAlchemy implementation of NotificationRepositoryInterface."""

from typing import Any, Dict, List, Optional

from sqlalchemy import and_, case, desc, func, or_
from sqlalchemy.orm import Query, Session

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP
from models.notification import (
    Notification,
    NotificationEventStatus,
    NotificationGeneralStatus,
    NotificationRespondStatus,
    NotificationType,
)
from repositories.base_repository import BaseRepository
from repositories.interfaces.notification_repository_interface import (
    NotificationRepositoryInterface,
)
from schemas.notification import NotificationCreate, NotificationUpdate
from utils.datetime_utils import to_utc, utc_now


class NotificationRepository(BaseRepository[Notification], NotificationRepositoryInterface):
    def __init__(self, db: Session) -> None:
        super().__init__(db, Notification)

    def _build_user_active_query(self, user_id: int) -> Query:
        return self.db.query(Notification).filter(Notification.user_id == user_id)

    def create_notification(
        self,
        notification: NotificationCreate,
        *,
        user_id: int,
        event_status: Optional[NotificationEventStatus],
        respond_status: Optional[NotificationRespondStatus],
        general_status: Optional[NotificationGeneralStatus],
    ) -> Notification:
        scheduled_at = (
            to_utc(notification.scheduled_at) if notification.scheduled_at is not None else None
        )
        db_notification = Notification(
            notification_type=notification.notification_type,
            title=notification.title,
            message=notification.message,
            user_id=user_id,
            event_id=notification.event_id,
            scheduled_at=scheduled_at,
            event_status=event_status,
            respond_status=respond_status,
            general_status=general_status,
        )
        return self.add(db_notification, commit=True)

    def list_by_user(
        self,
        user_id: int,
        *,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
    ) -> List[Notification]:
        return (
            self._build_user_active_query(user_id)
            .order_by(desc(Notification.created_at), desc(Notification.id))
            .offset(skip)
            .limit(limit)
            .all()
        )

    def count_by_user(self, user_id: int) -> int:
        return self._build_user_active_query(user_id).count()

    def update_notification(
        self, notification: Notification, notification_update: NotificationUpdate
    ) -> Notification:
        update_data = notification_update.model_dump(exclude_unset=True)
        if "scheduled_at" in update_data and update_data["scheduled_at"] is not None:
            update_data["scheduled_at"] = to_utc(update_data["scheduled_at"])
        for field, value in update_data.items():
            setattr(notification, field, value)
        notification.updated_at = utc_now()
        self.db.commit()
        self.db.refresh(notification)
        return notification

    def mark_all_read(self, user_id: int) -> int:
        now = utc_now()
        event_updated = (
            self.db.query(Notification)
            .filter(
                Notification.user_id == user_id,
                Notification.notification_type == NotificationType.EVENT,
                Notification.event_status == NotificationEventStatus.UNREAD,
            )
            .update(
                {
                    Notification.event_status: NotificationEventStatus.READ,
                    Notification.updated_at: now,
                },
                synchronize_session=False,
            )
        )
        general_updated = (
            self.db.query(Notification)
            .filter(
                Notification.user_id == user_id,
                Notification.notification_type == NotificationType.GENERAL,
                Notification.general_status.in_(
                    [NotificationGeneralStatus.PENDING, NotificationGeneralStatus.SENT]
                ),
            )
            .update(
                {
                    Notification.general_status: NotificationGeneralStatus.READ,
                    Notification.updated_at: now,
                },
                synchronize_session=False,
            )
        )
        self.db.commit()
        return int(event_updated + general_updated)

    def update_status_by_message(
        self,
        *,
        user_id: int,
        message: str,
        notification_type: NotificationType,
        status_field: str,
        status_value: Any,
    ) -> List[Notification]:
        notifications = (
            self.db.query(Notification)
            .filter(
                and_(
                    Notification.user_id == user_id,
                    Notification.message == message,
                    Notification.notification_type == notification_type,
                )
            )
            .all()
        )
        if not notifications:
            return []

        now = utc_now()
        for item in notifications:
            setattr(item, status_field, status_value)
            item.updated_at = now
        self.db.commit()
        return notifications

    def get_stats(self, user_id: int) -> Dict[str, Any]:
        rows = (
            self.db.query(Notification.notification_type, func.count(Notification.id))
            .filter(Notification.user_id == user_id)
            .group_by(Notification.notification_type)
            .all()
        )
        by_type = {ntype.value: 0 for ntype in NotificationType}
        total = 0
        for ntype, count in rows:
            key = ntype.value if hasattr(ntype, "value") else str(ntype)
            by_type[key] = count
            total += count

        summary = (
            self.db.query(
                func.coalesce(
                    func.sum(
                        case(
                            (
                                and_(
                                    Notification.notification_type == NotificationType.EVENT,
                                    Notification.event_status == NotificationEventStatus.UNREAD,
                                ),
                                1,
                            ),
                            else_=0,
                        )
                    ),
                    0,
                ).label("event_unread_count"),
                func.coalesce(
                    func.sum(
                        case(
                            (
                                and_(
                                    Notification.notification_type == NotificationType.EVENT,
                                    Notification.event_status == NotificationEventStatus.READ,
                                ),
                                1,
                            ),
                            else_=0,
                        )
                    ),
                    0,
                ).label("event_read_count"),
                func.coalesce(
                    func.sum(
                        case(
                            (
                                and_(
                                    Notification.notification_type == NotificationType.RESPOND,
                                    Notification.respond_status
                                    == NotificationRespondStatus.RESPONDED,
                                ),
                                1,
                            ),
                            else_=0,
                        )
                    ),
                    0,
                ).label("responded_count"),
                func.coalesce(
                    func.sum(
                        case(
                            (
                                and_(
                                    Notification.notification_type == NotificationType.RESPOND,
                                    Notification.respond_status
                                    == NotificationRespondStatus.PENDING_RESPONSE,
                                ),
                                1,
                            ),
                            else_=0,
                        )
                    ),
                    0,
                ).label("pending_respond_count"),
                func.coalesce(
                    func.sum(
                        case(
                            (
                                and_(
                                    Notification.notification_type == NotificationType.GENERAL,
                                    or_(
                                        Notification.general_status
                                        == NotificationGeneralStatus.PENDING,
                                        Notification.general_status
                                        == NotificationGeneralStatus.SENT,
                                    ),
                                ),
                                1,
                            ),
                            else_=0,
                        )
                    ),
                    0,
                ).label("general_unread_count"),
            )
            .filter(Notification.user_id == user_id)
            .one()
        )

        event_unread = int(summary.event_unread_count or 0)
        event_read = int(summary.event_read_count or 0)
        responded = int(summary.responded_count or 0)
        pending_respond = int(summary.pending_respond_count or 0)
        general_unread = int(summary.general_unread_count or 0)

        return {
            "total": total,
            "by_type": by_type,
            "unread_count": event_unread + pending_respond + general_unread,
            "responded_count": responded,
            "pending_respond_count": pending_respond,
            "event_read_count": event_read,
            "event_unread_count": event_unread,
            "general_pending_count": general_unread,
        }
