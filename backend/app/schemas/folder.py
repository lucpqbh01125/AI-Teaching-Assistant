"""Pydantic schemas for Folder and FolderContent resources."""

from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator


class FolderBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(default=None, max_length=512)
    parent_id: Optional[int] = Field(default=None, gt=0)

    model_config = ConfigDict(str_strip_whitespace=True)


class FolderCreate(FolderBase):
    pass


class FolderUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    description: Optional[str] = Field(default=None, max_length=512)
    parent_id: Optional[int] = Field(default=None, ge=0)

    model_config = ConfigDict(str_strip_whitespace=True)

    @model_validator(mode="after")
    def reject_null_required_fields(self) -> "FolderUpdate":
        if "name" in self.model_fields_set and self.name is None:
            raise ValueError("name cannot be null")
        return self


class FolderMove(BaseModel):
    new_parent_id: Optional[int] = Field(default=None, gt=0)


class FolderInDB(FolderBase):
    id: int
    owner_id: int
    is_deleted: bool
    deleted_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class FolderResponse(FolderInDB):
    document_count: Optional[int] = None
    subfolder_count: Optional[int] = None


class FolderTreeNode(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    parent_id: Optional[int] = None
    document_count: int = 0
    subfolder_count: int = 0
    children: List["FolderTreeNode"] = Field(default_factory=list)
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class FolderListResponse(BaseModel):
    total: int
    items: List[FolderResponse]

    model_config = ConfigDict(from_attributes=True)


class FolderTreeResponse(BaseModel):
    total: int
    tree: List[FolderTreeNode]

    model_config = ConfigDict(from_attributes=True)


class FolderTrashResponse(BaseModel):
    total: int
    items: List[FolderResponse]

    model_config = ConfigDict(from_attributes=True)


class DocumentMove(BaseModel):
    folder_id: Optional[int] = Field(default=None, gt=0)


class FolderContentItem(BaseModel):
    id: int
    name: str
    type: Literal["folder", "document"]
    size: Optional[int] = None
    size_formatted: Optional[str] = None
    file_type: Optional[str] = None
    extension: Optional[str] = None
    status: Optional[str] = None
    document_count: Optional[int] = None
    subfolder_count: Optional[int] = None
    total_size: Optional[int] = None
    total_size_formatted: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class FolderContentResponse(BaseModel):
    total: int
    items: List[FolderContentItem]
    folder_info: Optional[FolderResponse] = None

    model_config = ConfigDict(from_attributes=True)


class FolderRestoreResponse(BaseModel):
    message: str
    folder: FolderResponse


FolderTreeNode.model_rebuild()
