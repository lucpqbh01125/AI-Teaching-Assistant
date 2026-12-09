"""Pydantic schemas for Document resources."""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field

from models.document import DocumentStatus


class DocumentBase(BaseModel):
    original_name: str = Field(..., min_length=1, max_length=255)


class DocumentCreate(DocumentBase):
    pass


class DocumentUpdate(BaseModel):
    original_name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    status: Optional[DocumentStatus] = None
    folder_id: Optional[int] = Field(default=None, gt=0)


class DocumentInDB(DocumentBase):
    id: int
    filename: str
    file_path: str
    file_size: int
    file_type: str
    owner_id: int
    status: str
    folder_id: Optional[int] = None
    processing_error: Optional[str] = None
    is_deleted: bool = False
    deleted_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class DocumentResponse(DocumentInDB):
    folder_name: Optional[str] = None
    has_extracted_text: bool = False


class DocumentListResponse(BaseModel):
    total: int
    items: List[DocumentResponse]

    model_config = ConfigDict(from_attributes=True)


class DocumentRestoreRequest(BaseModel):
    folder_id: Optional[int] = Field(default=None, gt=0)


class DocumentTrashResponse(BaseModel):
    total: int
    items: List[DocumentResponse]

    model_config = ConfigDict(from_attributes=True)
