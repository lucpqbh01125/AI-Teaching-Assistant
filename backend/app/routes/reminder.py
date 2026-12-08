"""Event reminder routes protected by internal API key or user JWT."""

from typing import List, Union

from fastapi import APIRouter, Depends

from dependencies.deps import verify_internal_or_authenticated
from dependencies.services import get_reminder_service
from schemas.reminder import ReminderEventData, SendReminderItem
from services.interfaces import ReminderServiceInterface

router = APIRouter()


@router.post("/process")
def process_reminder(
    event_data: ReminderEventData,
    reminder_service: ReminderServiceInterface = Depends(get_reminder_service),
    _=Depends(verify_internal_or_authenticated),
):
    """Evaluate reminder eligibility for an event and mark it reminded."""
    return reminder_service.process_event_reminder(event_data)


@router.post("/send_reminder")
async def api_send_reminder(
    payload: Union[SendReminderItem, List[SendReminderItem]],
    reminder_service: ReminderServiceInterface = Depends(get_reminder_service),
    _=Depends(verify_internal_or_authenticated),
):
    """Deliver reminder(s) as in-app notifications for a single item or batch list."""
    if isinstance(payload, list):
        results = await reminder_service.send_reminders(payload)
        return {"results": results, "count": len(results)}

    results = await reminder_service.send_reminders([payload])
    return results[0]
