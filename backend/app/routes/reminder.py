"""Event reminder routes protected by internal API key or self-only user JWT."""

from typing import List, Optional, Union

from fastapi import APIRouter, Depends

from core.constants import MAX_REMINDER_BATCH_SIZE
from core.exceptions import BadRequestError, ForbiddenError
from dependencies.deps import verify_internal_or_authenticated
from dependencies.services import get_reminder_service
from models.user import User
from schemas.reminder import ReminderEventData, SendReminderItem
from services.interfaces import ReminderServiceInterface

router = APIRouter()


@router.post("/process")
def process_reminder(
    event_data: ReminderEventData,
    reminder_service: ReminderServiceInterface = Depends(get_reminder_service),
    caller: Optional[User] = Depends(verify_internal_or_authenticated),
):
    """Evaluate reminder eligibility for an event and mark it reminded."""
    if caller is not None:
        if event_data.owner_id is not None and event_data.owner_id != caller.id:
            raise ForbiddenError("Cross-user reminder processing requires X-Internal-API-Key")
        event_data = event_data.model_copy(update={"owner_id": caller.id})
    return reminder_service.process_event_reminder(event_data)


@router.post("/send_reminder")
def api_send_reminder(
    payload: Union[SendReminderItem, List[SendReminderItem]],
    reminder_service: ReminderServiceInterface = Depends(get_reminder_service),
    caller: Optional[User] = Depends(verify_internal_or_authenticated),
):
    """Deliver reminder(s) as in-app notifications for a single item or bounded batch list."""
    items = payload if isinstance(payload, list) else [payload]
    if not items:
        raise BadRequestError("At least one reminder item is required")
    if len(items) > MAX_REMINDER_BATCH_SIZE:
        raise BadRequestError(
            f"Batch size exceeds maximum limit of {MAX_REMINDER_BATCH_SIZE} items"
        )

    if caller is not None:
        scoped_items: List[SendReminderItem] = []
        for item in items:
            if item.owner_id is not None and item.owner_id != caller.id:
                raise ForbiddenError("Cross-user reminder delivery requires X-Internal-API-Key")
            scoped_items.append(item.model_copy(update={"owner_id": caller.id}))
        items = scoped_items

    results = reminder_service.send_reminders(items)
    if isinstance(payload, list):
        return {"results": results, "count": len(results)}
    return results[0]
