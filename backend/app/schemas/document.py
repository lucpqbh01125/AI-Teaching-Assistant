"""Pydantic schemas for Document resources."""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator


class DocumentBase(BaseModel):
    original_name: str = Field(..., min_length=1, max_length=255)

    model_config = ConfigDict(str_strip_whitespace=True)


class DocumentUpdate(BaseModel):
    original_name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    folder_id: Optional[int] = Field(default=None, gt=0)

    model_config = ConfigDict(str_strip_whitespace=True)

    @model_validator(mode="after")
    def reject_null_required_fields(self) -> "DocumentUpdate":
        if "original_name" in self.model_fields_set and self.original_name is None:
            raise ValueError("original_name cannot be null")
        return self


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
