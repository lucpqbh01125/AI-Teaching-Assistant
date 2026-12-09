"""Notification business logic with strict user ownership, event verification, and type invariants."""

from typing import Any, Dict, Optional, Tuple

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP
from core.exceptions import (
    BadRequestError,
    ForbiddenError,
    NotFoundError,
    ensure_owned_resource,
)
from models.notification import (
    Notification,
    NotificationEventStatus,
    NotificationGeneralStatus,
    NotificationRespondStatus,
    NotificationType,
)
from repositories.interfaces.event_repository_interface import EventRepositoryInterface
from repositories.interfaces.notification_repository_interface import (
    NotificationRepositoryInterface,
)
from repositories.interfaces.user_repository_interface import UserRepositoryInterface
from schemas.notification import (
    NotificationCreate,
    NotificationListResponse,
    NotificationResponse,
    NotificationStatsResponse,
    NotificationUpdate,
)
from services.interfaces.notification_service_interface import NotificationServiceInterface
from utils.datetime_utils import is_future, utc_now


def _initial_statuses_for_type(
    notification_type: NotificationType,
) -> Tuple[
    Optional[NotificationEventStatus],
    Optional[NotificationRespondStatus],
    Optional[NotificationGeneralStatus],
]:
    event_status = (
        NotificationEventStatus.UNREAD
        if notification_type == NotificationType.EVENT
        else None
    )
    respond_status = (
        NotificationRespondStatus.PENDING_RESPONSE
        if notification_type == NotificationType.RESPOND
        else None
    )
    general_status = (
        NotificationGeneralStatus.PENDING
        if notification_type == NotificationType.GENERAL
        else None
    )
    return event_status, respond_status, general_status


class NotificationService(NotificationServiceInterface):
    def __init__(
        self,
        notification_repo: NotificationRepositoryInterface,
        event_repo: EventRepositoryInterface,
        user_repo: UserRepositoryInterface,
    ) -> None:
        self._notification_repo = notification_repo
        self._event_repo = event_repo
        self._user_repo = user_repo

    def _get_owned_notification(
        self, notification_id: int, user_id: int
    ) -> Notification:
        notification = self._notification_repo.get_by_id(notification_id)
        return ensure_owned_resource(
            notification, user_id, resource_name="Notification", owner_attr="user_id"
        )

    def create_notification(
        self,
        notification_data: NotificationCreate,
        *,
        target_user_id: Optional[int] = None,
    ) -> NotificationResponse:
        """Create a notification for target_user_id after validating event_id ownership."""
        if target_user_id is not None:
            if (
                notification_data.user_id is not None
                and notification_data.user_id != target_user_id
            ):
                raise ForbiddenError("Cannot create notifications for another user")
            user_id = target_user_id
        else:
            if notification_data.user_id is None:
                raise BadRequestError("user_id is required")
            user_id = notification_data.user_id
            if self._user_repo.get_by_id(user_id) is None:
                raise NotFoundError(f"User {user_id} not found")

        if (
            notification_data.notification_type == NotificationType.EVENT
            and notification_data.event_id is not None
        ):
            event = self._event_repo.get_by_id(notification_data.event_id)
            ensure_owned_resource(event, user_id, resource_name="Event")

        event_status, respond_status, general_status = _initial_statuses_for_type(
            notification_data.notification_type
        )
        db_notification = self._notification_repo.create_notification(
            notification_data,
            user_id=user_id,
            event_status=event_status,
            respond_status=respond_status,
            general_status=general_status,
        )
        return NotificationResponse.model_validate(db_notification)

    def list_user_notifications(
        self,
        user_id: int,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
    ) -> NotificationListResponse:
        notifications = self._notification_repo.list_by_user(
            user_id, skip=skip, limit=limit
        )
        total = self._notification_repo.count_by_user(user_id)
        return NotificationListResponse(
            total=total,
            notifications=[NotificationResponse.model_validate(n) for n in notifications],
        )

    def get_user_notification(
        self, notification_id: int, user_id: int
    ) -> NotificationResponse:
        db_notification = self._get_owned_notification(notification_id, user_id)
        return NotificationResponse.model_validate(db_notification)

    def update_user_notification(
        self,
        notification_id: int,
        notification_update: NotificationUpdate,
        user_id: int,
    ) -> NotificationResponse:
        db_notification = self._get_owned_notification(notification_id, user_id)
        ntype = db_notification.notification_type

        if notification_update.event_status is not None and ntype != NotificationType.EVENT:
            raise BadRequestError("event_status can only be updated on EVENT notifications")
        if notification_update.respond_status is not None and ntype != NotificationType.RESPOND:
            raise BadRequestError("respond_status can only be updated on RESPOND notifications")
        if notification_update.general_status is not None and ntype != NotificationType.GENERAL:
            raise BadRequestError("general_status can only be updated on GENERAL notifications")
        if notification_update.scheduled_at is not None:
            if ntype != NotificationType.GENERAL:
                raise BadRequestError("scheduled_at can only be set on GENERAL notifications")
            if not is_future(notification_update.scheduled_at):
                raise BadRequestError("scheduled_at must be in the future")

        updated = self._notification_repo.update_notification(
            db_notification, notification_update
        )
        return NotificationResponse.model_validate(updated)

    def mark_all_read(self, user_id: int) -> Dict[str, Any]:
        updated_count = self._notification_repo.mark_all_read(user_id)
        return {
            "message": f"Marked {updated_count} notifications as read",
            "updated_count": updated_count,
            "updated_at": utc_now().isoformat(),
        }

    def delete_user_notification(
        self, notification_id: int, user_id: int
    ) -> Dict[str, Any]:
        db_notification = self._get_owned_notification(notification_id, user_id)
        self._notification_repo.delete(db_notification)
        return {
            "message": f"Notification {notification_id} deleted successfully",
            "notification_id": notification_id,
            "deleted_at": utc_now().isoformat(),
        }

    def _update_status_by_message(
        self,
        *,
        user_id: int,
        message: str,
        notification_type: NotificationType,
        status_field: str,
        status_value: Any,
    ) -> Dict[str, Any]:
        updated_notifications = self._notification_repo.update_status_by_message(
            user_id=user_id,
            message=message,
            notification_type=notification_type,
            status_field=status_field,
            status_value=status_value,
        )
        if not updated_notifications:
            raise NotFoundError(
                f"No {notification_type.value.upper()} notifications found with the given message"
            )

        return {
            "message": f"Updated {len(updated_notifications)} {notification_type.value.upper()} notifications",
            "updated_count": len(updated_notifications),
            "notifications": [
                NotificationResponse.model_validate(n) for n in updated_notifications
            ],
            "updated_at": utc_now().isoformat(),
        }

    def update_respond_status_by_message(
        self,
        *,
        user_id: int,
        message: str,
        respond_status: NotificationRespondStatus,
    ) -> Dict[str, Any]:
        return self._update_status_by_message(
            user_id=user_id,
            message=message,
            notification_type=NotificationType.RESPOND,
            status_field="respond_status",
            status_value=respond_status,
        )

    def update_general_status_by_message(
        self,
        *,
        user_id: int,
        message: str,
        general_status: NotificationGeneralStatus,
    ) -> Dict[str, Any]:
        return self._update_status_by_message(
            user_id=user_id,
            message=message,
            notification_type=NotificationType.GENERAL,
            status_field="general_status",
            status_value=general_status,
        )

    def get_notification_stats(self, user_id: int) -> NotificationStatsResponse:
        stats = self._notification_repo.get_stats(user_id)
        return NotificationStatsResponse(**stats)
