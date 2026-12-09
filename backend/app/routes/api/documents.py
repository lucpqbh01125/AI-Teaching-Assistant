"""Document routes delegating all business, extraction, and storage logic to DocumentServiceInterface."""

from typing import Any, Dict, Literal, Optional, Union

from fastapi import APIRouter, BackgroundTasks, Body, Depends, File, Path, Query, UploadFile
from fastapi.responses import FileResponse

from core.constants import DEFAULT_TRASH_RETENTION_DAYS, MAX_TRASH_RETENTION_DAYS
from core.exceptions import BadRequestError
from dependencies.deps import PaginationParams, get_current_user, get_pagination
from dependencies.services import get_document_service
from models.user import User
from schemas.document import (
    DocumentListResponse,
    DocumentResponse,
    DocumentRestoreRequest,
    DocumentTrashResponse,
    DocumentUpdate,
)
from schemas.folder import DocumentMove
from services.document_service import run_document_extraction_task
from services.interfaces import DocumentServiceInterface

router = APIRouter()


@router.post("/upload", response_model=DocumentResponse)
def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    folder_id: Optional[int] = Query(default=None, gt=0),
    auto_process: bool = Query(default=True),
    document_service: DocumentServiceInterface = Depends(get_document_service),
    current_user: User = Depends(get_current_user),
):
    doc = document_service.upload_document(file, current_user.id, folder_id)
    if auto_process:
        background_tasks.add_task(run_document_extraction_task, doc.id)
    return doc


@router.get("/", response_model=DocumentListResponse)
def get_documents(
    pagination: PaginationParams = Depends(get_pagination),
    folder_id: Optional[Union[int, Literal["all"]]] = Query(default=None),
    document_service: DocumentServiceInterface = Depends(get_document_service),
    current_user: User = Depends(get_current_user),
):
    if isinstance(folder_id, int) and folder_id <= 0:
        raise BadRequestError("folder_id must be a positive integer or 'all'")
    return document_service.list_user_documents(
        current_user.id, pagination.skip, pagination.limit, folder_id
    )


# Trash routes declared before /{document_id}
@router.get("/trash", response_model=DocumentTrashResponse)
def get_trash_documents(
    pagination: PaginationParams = Depends(get_pagination),
    document_service: DocumentServiceInterface = Depends(get_document_service),
    current_user: User = Depends(get_current_user),
):
    return document_service.list_user_trash_documents(
        current_user.id, pagination.skip, pagination.limit
    )


@router.post("/trash/cleanup")
def cleanup_expired_documents(
    days: int = Query(
        default=DEFAULT_TRASH_RETENTION_DAYS, ge=1, le=MAX_TRASH_RETENTION_DAYS
    ),
    document_service: DocumentServiceInterface = Depends(get_document_service),
    current_user: User = Depends(get_current_user),
):
    """Permanently delete expired trash documents owned by the current user."""
    return document_service.cleanup_expired_documents(
        owner_id=current_user.id, days=days
    )


@router.get("/latest/download")
def download_latest_document(
    document_service: DocumentServiceInterface = Depends(get_document_service),
    current_user: User = Depends(get_current_user),
):
    file_info = document_service.download_latest_document(current_user.id)
    return FileResponse(
        path=file_info["file_path"],
        filename=file_info["filename"],
        media_type=file_info["content_type"],
        content_disposition_type="attachment",
        headers={"X-Content-Type-Options": "nosniff"},
    )


@router.delete("/latest/download/cache")
def clear_download_cache(
    document_service: DocumentServiceInterface = Depends(get_document_service),
    current_user: User = Depends(get_current_user),
):
    return document_service.clear_latest_download_cache(current_user.id)


@router.post("/{document_id}/restore")
def restore_document(
    document_id: int = Path(..., gt=0),
    restore_request: DocumentRestoreRequest = Body(default_factory=DocumentRestoreRequest),
    document_service: DocumentServiceInterface = Depends(get_document_service),
    current_user: User = Depends(get_current_user),
):
    return document_service.restore_document(
        document_id, current_user.id, restore_request
    )


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(
    document_id: int = Path(..., gt=0),
    document_service: DocumentServiceInterface = Depends(get_document_service),
    current_user: User = Depends(get_current_user),
):
    return document_service.get_document(document_id, current_user.id)


@router.put("/{document_id}", response_model=DocumentResponse)
def update_document(
    document_update: DocumentUpdate,
    document_id: int = Path(..., gt=0),
    document_service: DocumentServiceInterface = Depends(get_document_service),
    current_user: User = Depends(get_current_user),
):
    return document_service.update_document(
        document_id, document_update, current_user.id
    )


@router.delete("/{document_id}")
def delete_document(
    document_id: int = Path(..., gt=0),
    hard_delete: bool = Query(default=False),
    document_service: DocumentServiceInterface = Depends(get_document_service),
    current_user: User = Depends(get_current_user),
):
    return document_service.delete_document(document_id, current_user.id, hard_delete)


@router.get("/{document_id}/download")
def download_document(
    document_id: int = Path(..., gt=0),
    document_service: DocumentServiceInterface = Depends(get_document_service),
    current_user: User = Depends(get_current_user),
):
    file_info = document_service.download_document(document_id, current_user.id)
    return FileResponse(
        path=file_info["file_path"],
        filename=file_info["filename"],
        media_type=file_info["content_type"],
        content_disposition_type="attachment",
        headers={"X-Content-Type-Options": "nosniff"},
    )


@router.post("/{document_id}/process")
def process_document(
    background_tasks: BackgroundTasks,
    document_id: int = Path(..., gt=0),
    async_mode: bool = Query(default=False),
    document_service: DocumentServiceInterface = Depends(get_document_service),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    if async_mode:
        result = document_service.process_document(
            document_id, current_user.id, run_sync=False
        )
        if result.get("queued"):
            background_tasks.add_task(
                run_document_extraction_task, document_id, already_claimed=True
            )
        return result
    return document_service.process_document(document_id, current_user.id)


@router.post("/{document_id}/move")
def move_document_to_folder(
    move_data: DocumentMove,
    document_id: int = Path(..., gt=0),
    document_service: DocumentServiceInterface = Depends(get_document_service),
    current_user: User = Depends(get_current_user),
):
    return document_service.move_document_to_folder(
        document_id, current_user.id, move_data.folder_id
    )
