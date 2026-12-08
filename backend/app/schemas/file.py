"""Pydantic schemas for File storage endpoints."""

from typing import List

from pydantic import BaseModel


class FileResponse(BaseModel):
    filename: str
    original_filename: str
    content_type: str
    size: int
    path: str


class FileListItem(BaseModel):
    filename: str
    path: str
    size: int
    extension: str


class FileListResponse(BaseModel):
    files: List[FileListItem]
    total: int


class FileDeleteResponse(BaseModel):
    success: bool
    message: str
