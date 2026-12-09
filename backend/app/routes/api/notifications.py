"""Notification routes with static routes ordered before /{notification_id} and ownership scoping."""

from typing import Optional

from fastapi import APIRouter, Depends, Path

from core.exceptions import ForbiddenError
from dependencies.deps import (
    PaginationParams,
    get_current_user,
    get_pagination,
    verify_internal_or_authenticated,
)
from dependencies.services import get_notification_service
from models.user import User
from schemas.notification import (
    NotificationCreate,
    NotificationGeneralStatusUpdate,
    NotificationListResponse,
    NotificationRespondStatusUpdate,
    NotificationResponse,
    NotificationStatsResponse,
    NotificationUpdate,
)
from services.interfaces import NotificationServiceInterface

router = APIRouter()


@router.post("/", response_model=NotificationResponse)
def create_notification_endpoint(
    notification: NotificationCreate,
    notification_service: NotificationServiceInterface = Depends(
        get_notification_service
    ),
    current_user: User = Depends(get_current_user),
):
    return notification_service.create_notification(
        notification, target_user_id=current_user.id
    )


@router.post("/external", response_model=NotificationResponse)
def create_external_notification_endpoint(
    notification: NotificationCreate,
    notification_service: NotificationServiceInterface = Depends(
        get_notification_service
    ),
    caller: Optional[User] = Depends(verify_internal_or_authenticated),
):
    """
    Create notification from an internal service (X-Internal-API-Key).
    Regular JWT users can only create notifications for themselves.
    """
    if caller is not None:
        if notification.user_id is not None and caller.id != notification.user_id:
            raise ForbiddenError(
                "External cross-user notifications require X-Internal-API-Key"
            )
        return notification_service.create_notification(
            notification, target_user_id=caller.id
        )
    return notification_service.create_notification(notification)


@router.get("/", response_model=NotificationListResponse)
def get_user_notifications_endpoint(
    pagination: PaginationParams = Depends(get_pagination),
    notification_service: NotificationServiceInterface = Depends(
        get_notification_service
    ),
    current_user: User = Depends(get_current_user),
):
    return notification_service.list_user_notifications(
        current_user.id,
        skip=pagination.skip,
        limit=pagination.limit,
    )


# Static routes declared BEFORE /{notification_id} to prevent route shadowing
@router.get("/stats", response_model=NotificationStatsResponse)
def get_notification_stats_endpoint(
    notification_service: NotificationServiceInterface = Depends(
        get_notification_service
    ),
    current_user: User = Depends(get_current_user),
):
    return notification_service.get_notification_stats(current_user.id)


@router.post("/mark-all-read")
def mark_all_notifications_read_endpoint(
    notification_service: NotificationServiceInterface = Depends(
        get_notification_service
    ),
    current_user: User = Depends(get_current_user),
):
    return notification_service.mark_all_read(current_user.id)


@router.patch("/respond-status")
def update_respond_status_by_message_endpoint(
    status_update: NotificationRespondStatusUpdate,
    notification_service: NotificationServiceInterface = Depends(
        get_notification_service
    ),
    current_user: User = Depends(get_current_user),
):
    return notification_service.update_respond_status_by_message(
        user_id=current_user.id,
        message=status_update.message,
        respond_status=status_update.respond_status,
    )


@router.patch("/general-status")
def update_general_status_by_message_endpoint(
    status_update: NotificationGeneralStatusUpdate,
    notification_service: NotificationServiceInterface = Depends(
        get_notification_service
    ),
    current_user: User = Depends(get_current_user),
):
    return notification_service.update_general_status_by_message(
        user_id=current_user.id,
        message=status_update.message,
        general_status=status_update.general_status,
    )


@router.get("/{notification_id}", response_model=NotificationResponse)
def get_notification_endpoint(
    notification_id: int = Path(..., gt=0),
    notification_service: NotificationServiceInterface = Depends(
        get_notification_service
    ),
    current_user: User = Depends(get_current_user),
):
    return notification_service.get_user_notification(notification_id, current_user.id)


@router.put("/{notification_id}", response_model=NotificationResponse)
def update_notification_endpoint(
    notification_update: NotificationUpdate,
    notification_id: int = Path(..., gt=0),
    notification_service: NotificationServiceInterface = Depends(
        get_notification_service
    ),
    current_user: User = Depends(get_current_user),
):
    return notification_service.update_user_notification(
        notification_id, notification_update, current_user.id
    )


@router.delete("/{notification_id}")
def delete_notification_endpoint(
    notification_id: int = Path(..., gt=0),
    notification_service: NotificationServiceInterface = Depends(
        get_notification_service
    ),
    current_user: User = Depends(get_current_user),
):
    return notification_service.delete_user_notification(
        notification_id, current_user.id
    )
