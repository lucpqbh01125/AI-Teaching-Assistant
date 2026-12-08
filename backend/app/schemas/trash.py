"""Pydantic schemas for Trash bulk operations."""

from datetime import datetime
from typing import List, Literal

from pydantic import BaseModel, ConfigDict, Field

from core.constants import MAX_BULK_TRASH_ITEMS
from utils.datetime_utils import utc_now


class TrashItemIdentifier(BaseModel):
    id: int = Field(..., gt=0)
    type: Literal["document", "folder"]


class BulkHardDeleteRequest(BaseModel):
    items: List[TrashItemIdentifier] = Field(..., min_length=1, max_length=MAX_BULK_TRASH_ITEMS)


class DeletedItemInfo(BaseModel):
    id: int
    type: Literal["document", "folder"]
    name: str
    deleted_at: datetime

    model_config = ConfigDict(from_attributes=True)


class FailedItemInfo(BaseModel):
    id: int
    type: str
    reason: str


class BulkHardDeleteResponse(BaseModel):
    message: str
    total_requested: int
    successfully_deleted: int
    failed_to_delete: int
    deleted_items: List[DeletedItemInfo] = Field(default_factory=list)
    failed_items: List[FailedItemInfo] = Field(default_factory=list)
    operation_completed_at: datetime = Field(default_factory=utc_now)

    model_config = ConfigDict(from_attributes=True)
