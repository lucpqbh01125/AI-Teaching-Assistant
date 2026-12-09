"""User-scoped file storage routes with path-traversal protection."""

from typing import Optional

from fastapi import APIRouter, Depends, File, Path, Query, UploadFile

from dependencies.deps import get_current_user
from dependencies.services import get_file_service
from models.user import User
from schemas.file import FileDeleteResponse, FileListResponse, FileResponse
from services.interfaces import FileServiceInterface

router = APIRouter()


@router.post("/upload", response_model=FileResponse)
def upload_file(
    file: UploadFile = File(...),
    subfolder: Optional[str] = Query(default=None, max_length=255),
    file_service: FileServiceInterface = Depends(get_file_service),
    current_user: User = Depends(get_current_user),
):
    return file_service.save_file_to_subfolder(
        file, user_id=current_user.id, subfolder=subfolder or ""
    )


@router.get("/list", response_model=FileListResponse)
def get_files(
    subfolder: Optional[str] = Query(default=None, max_length=255),
    file_service: FileServiceInterface = Depends(get_file_service),
    current_user: User = Depends(get_current_user),
):
    files = file_service.list_files(user_id=current_user.id, subfolder=subfolder or "")
    return {"files": files, "total": len(files)}


@router.delete("/{file_path:path}", response_model=FileDeleteResponse)
def remove_file(
    file_path: str = Path(..., min_length=1, max_length=512),
    file_service: FileServiceInterface = Depends(get_file_service),
    current_user: User = Depends(get_current_user),
):
    success = file_service.delete_file(file_path, user_id=current_user.id)
    if success:
        return {"success": True, "message": f"Deleted file: {file_path}"}
    return {
        "success": False,
        "message": f"Unable to delete file '{file_path}': file not found.",
    }
