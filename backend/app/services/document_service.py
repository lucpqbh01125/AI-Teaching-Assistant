"""Document management business logic with real text extraction, safe paths, and atomic trash/restore."""

import logging
import os
from typing import Any, Dict, List, Optional, Union

from fastapi import UploadFile

from cache.redis_client import delete_cache
from core.config import settings
from core.constants import (
    DEFAULT_LIMIT,
    DEFAULT_SKIP,
    DEFAULT_TRASH_RETENTION_DAYS,
    ERR_DOCUMENT_EXTRACTION_FAILED,
    FORBIDDEN_EXTENSIONS,
    MAX_TRASH_RETENTION_DAYS,
    TRASH_EMPTY_BATCH_SIZE,
)
from core.exceptions import (
    BadRequestError,
    ConflictError,
    NotFoundError,
    ensure_owned_resource,
)
from database.session import SessionLocal
from models.document import Document, DocumentStatus
from models.folder import Folder
from repositories.document_repository import DocumentRepository
from repositories.interfaces.document_repository_interface import DocumentRepositoryInterface
from repositories.interfaces.folder_repository_interface import FolderRepositoryInterface
from schemas.document import (
    DocumentListResponse,
    DocumentResponse,
    DocumentRestoreRequest,
    DocumentTrashResponse,
    DocumentUpdate,
)
from services.interfaces.document_service_interface import DocumentServiceInterface
from utils.datetime_utils import utc_now
from utils.document_extractor import extract_text_from_file
from utils.file_handler import (
    delete_file,
    get_file_extension,
    get_safe_media_type,
    resolve_stored_file_path,
    sanitize_filename,
    save_file,
    validate_file,
)

logger = logging.getLogger(__name__)


def _to_document_response(
    doc: Document, *, folder_name_override: Optional[str] = None, use_override: bool = False
) -> DocumentResponse:
    response = DocumentResponse.model_validate(doc)
    if use_override:
        response.folder_name = folder_name_override
    elif doc.folder_id and doc.folder:
        if doc.is_deleted or not doc.folder.is_deleted:
            response.folder_name = doc.folder.name
    response.has_extracted_text = (doc.extracted_char_count or 0) > 0
    return response


def _build_download_info(document: Document) -> Dict[str, Any]:
    resolved = resolve_stored_file_path(document.file_path)
    if resolved is None or not resolved.exists() or not resolved.is_file():
        raise NotFoundError("File does not exist on server")
    safe_name = sanitize_filename(document.original_name) or document.filename
    return {
        "file_path": str(resolved),
        "filename": safe_name,
        "content_type": get_safe_media_type(document.filename or safe_name),
    }


def _extract_and_persist_document(
    repo: DocumentRepositoryInterface, document: Document
) -> Dict[str, Any]:
    """Run text extraction on a claimed document and persist READY or FAILED state."""
    resolved = resolve_stored_file_path(document.file_path)
    if resolved is None:
        repo.update_processing_result(
            document,
            status=DocumentStatus.FAILED.value,
            processing_error="File path is invalid or missing",
        )
        return {
            "id": document.id,
            "status": DocumentStatus.FAILED.value,
            "message": "Document processing failed: file not found",
        }

    text, error = extract_text_from_file(resolved)
    if error:
        repo.update_processing_result(
            document,
            status=DocumentStatus.FAILED.value,
            processing_error=error,
        )
        return {
            "id": document.id,
            "status": DocumentStatus.FAILED.value,
            "message": f"Document processing failed: {error}",
        }

    repo.update_processing_result(
        document,
        status=DocumentStatus.READY.value,
        extracted_text=text,
        processing_error=None,
    )
    return {
        "id": document.id,
        "status": DocumentStatus.READY.value,
        "extracted_chars": len(text),
        "message": f"Document {document.id} processed successfully",
    }


def run_document_extraction_task(
    document_id: int, *, already_claimed: bool = False
) -> None:
    """Background task that extracts text from a stored document and marks it ready/failed."""
    db = SessionLocal()
    try:
        repo = DocumentRepository(db)
        if not already_claimed and not repo.claim_for_processing(document_id):
            return
        doc = repo.get_active(document_id)
        if doc is None:
            return
        _extract_and_persist_document(repo, doc)
    except Exception:
        logger.exception("Document extraction background task failed for doc %s", document_id)
        db.rollback()
        try:
            repo = DocumentRepository(db)
            doc = repo.get_active(document_id)
            if doc:
                repo.update_processing_result(
                    doc,
                    status=DocumentStatus.FAILED.value,
                    processing_error=ERR_DOCUMENT_EXTRACTION_FAILED,
                )
        except Exception:
            logger.exception("Failed to record extraction error state for doc %s", document_id)
    finally:
        db.close()


class DocumentService(DocumentServiceInterface):
    def __init__(
        self,
        document_repo: DocumentRepositoryInterface,
        folder_repo: FolderRepositoryInterface,
    ) -> None:
        self._document_repo = document_repo
        self._folder_repo = folder_repo

    def _get_owned_active_document(self, document_id: int, owner_id: int) -> Document:
        document = self._document_repo.get_active(document_id)
        return ensure_owned_resource(document, owner_id, resource_name="Document")

    def _get_owned_active_folder(
        self, folder_id: Optional[int], owner_id: int
    ) -> Optional[Folder]:
        if folder_id is None:
            return None
        folder = self._folder_repo.get_active(folder_id)
        return ensure_owned_resource(folder, owner_id, resource_name="Folder")

    def upload_document(
        self,
        file: UploadFile,
        owner_id: int,
        folder_id: Optional[int] = None,
    ) -> DocumentResponse:
        """Validate, store, and register an uploaded document (cleans up disk on DB error)."""
        error_message = validate_file(file)
        if error_message:
            raise BadRequestError(error_message)

        folder = self._get_owned_active_folder(folder_id, owner_id)
        safe_original_name = sanitize_filename(file.filename)

        if self._document_repo.check_name_exists(safe_original_name, owner_id, folder_id):
            location = f"folder '{folder.name}'" if folder else "root folder"
            raise ConflictError(f"File '{safe_original_name}' already exists in {location}")

        relative_path, written_size = save_file(file, owner_id, skip_validation=True)
        try:
            document_data = {
                "filename": os.path.basename(relative_path),
                "original_name": safe_original_name,
                "file_path": relative_path,
                "file_size": written_size,
                "file_type": get_safe_media_type(safe_original_name),
                "folder_id": folder_id,
                "status": DocumentStatus.UPLOADED.value,
            }
            db_document = self._document_repo.create_document(document_data, owner_id)
        except Exception:
            delete_file(relative_path)
            raise

        return _to_document_response(
            db_document,
            folder_name_override=folder.name if folder else None,
            use_override=True,
        )

    def list_user_documents(
        self,
        owner_id: int,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
        folder_id: Optional[Union[int, str]] = None,
    ) -> DocumentListResponse:
        if isinstance(folder_id, int):
            self._get_owned_active_folder(folder_id, owner_id)
        total = self._document_repo.count_by_owner(owner_id, folder_id=folder_id)
        documents = self._document_repo.list_by_owner(
            owner_id, skip, limit, folder_id=folder_id
        )
        return DocumentListResponse(
            total=total,
            items=[_to_document_response(doc) for doc in documents],
        )

    def get_document(self, document_id: int, owner_id: int) -> DocumentResponse:
        document = self._get_owned_active_document(document_id, owner_id)
        return _to_document_response(document)

    def update_document(
        self,
        document_id: int,
        document_update: DocumentUpdate,
        owner_id: int,
    ) -> DocumentResponse:
        document = self._get_owned_active_document(document_id, owner_id)
        folder_explicitly_set = "folder_id" in document_update.model_fields_set

        target_folder_id = (
            document_update.folder_id if folder_explicitly_set else document.folder_id
        )
        target_folder = None
        if folder_explicitly_set and target_folder_id is not None:
            target_folder = self._get_owned_active_folder(target_folder_id, owner_id)

        target_name = document.original_name
        if document_update.original_name is not None:
            sanitized_name = sanitize_filename(document_update.original_name)
            if not sanitized_name:
                raise BadRequestError("Document name cannot be empty")
            orig_ext = get_file_extension(document.original_name or document.filename)
            new_ext = get_file_extension(sanitized_name)
            if not new_ext and orig_ext:
                sanitized_name = f"{sanitized_name}{orig_ext}"
                new_ext = orig_ext
            if new_ext in FORBIDDEN_EXTENSIONS or (
                new_ext and new_ext not in settings.ALLOWED_EXTENSIONS
            ):
                raise BadRequestError("Unsupported or forbidden file extension")
            target_name = sanitized_name
            document_update = document_update.model_copy(
                update={"original_name": target_name}
            )

        if (
            document_update.original_name is not None or folder_explicitly_set
        ) and self._document_repo.check_name_exists(
            target_name,
            owner_id,
            target_folder_id,
            exclude_document_id=document_id,
        ):
            raise ConflictError(f"File '{target_name}' already exists in the target folder")

        updated = self._document_repo.update_document(document, document_update)
        if folder_explicitly_set:
            return _to_document_response(
                updated,
                folder_name_override=target_folder.name if target_folder else None,
                use_override=True,
            )
        return _to_document_response(updated)

    def delete_document(
        self,
        document_id: int,
        owner_id: int,
        hard_delete: bool = False,
    ) -> Dict[str, Any]:
        if hard_delete:
            document = ensure_owned_resource(
                self._document_repo.get_by_id(document_id), owner_id, resource_name="Document"
            )
            file_path = document.file_path
            self._document_repo.delete(document)
            delete_file(file_path)
            return {"message": f"Document {document_id} permanently deleted"}

        document = self._get_owned_active_document(document_id, owner_id)
        self._document_repo.soft_delete(document)
        return {"message": f"Document {document_id} moved to trash"}

    def download_document(self, document_id: int, owner_id: int) -> Dict[str, Any]:
        document = self._get_owned_active_document(document_id, owner_id)
        return _build_download_info(document)

    def download_latest_document(self, owner_id: int) -> Dict[str, Any]:
        document = self._document_repo.get_latest_by_owner(owner_id)
        if document is None:
            raise NotFoundError("No documents found for this user")
        return _build_download_info(document)

    def clear_latest_download_cache(self, owner_id: int) -> Dict[str, Any]:
        """Clear latest-download cache entry without duplicating files on disk."""
        delete_cache(f"last_downloaded_file:user_{owner_id}")
        return {"message": f"Cleared download cache for user {owner_id}"}

    def process_document(
        self, document_id: int, owner_id: int, *, run_sync: bool = True
    ) -> Dict[str, Any]:
        """Atomically claim the document, extract text, and transition status to ready (or failed)."""
        document = self._get_owned_active_document(document_id, owner_id)
        if document.status == DocumentStatus.READY.value and (document.extracted_char_count or 0) > 0:
            return {
                "id": document_id,
                "message": f"Document {document_id} has already been processed",
                "status": document.status,
                "queued": False,
            }
        if document.status == DocumentStatus.PROCESSING.value:
            return {
                "id": document_id,
                "status": DocumentStatus.PROCESSING.value,
                "message": f"Document {document_id} is already being processed",
                "queued": False,
            }

        if not self._document_repo.claim_for_processing(document_id):
            return {
                "id": document_id,
                "status": DocumentStatus.PROCESSING.value,
                "message": f"Document {document_id} is already being processed",
                "queued": False,
            }

        if not run_sync:
            return {
                "id": document_id,
                "status": DocumentStatus.PROCESSING.value,
                "message": f"Document {document_id} queued for processing",
                "queued": True,
            }

        claimed_doc = self._document_repo.get_active(document_id)
        if claimed_doc is None:
            raise NotFoundError("Document not found")
        try:
            return _extract_and_persist_document(self._document_repo, claimed_doc)
        except Exception:
            logger.exception("Sync document extraction failed for doc %s", document_id)
            self._document_repo.rollback()
            try:
                doc_to_fail = self._document_repo.get_active(document_id)
                if doc_to_fail is not None:
                    self._document_repo.update_processing_result(
                        doc_to_fail,
                        status=DocumentStatus.FAILED.value,
                        processing_error=ERR_DOCUMENT_EXTRACTION_FAILED,
                    )
            except Exception:
                logger.exception(
                    "Failed to record extraction error state for doc %s", document_id
                )
            raise

    def list_user_trash_documents(
        self,
        owner_id: int,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
    ) -> DocumentTrashResponse:
        documents = self._document_repo.list_trash_by_owner(owner_id, skip, limit)
        total = self._document_repo.count_trash_by_owner(owner_id)
        return DocumentTrashResponse(
            total=total,
            items=[_to_document_response(doc) for doc in documents],
        )

    def restore_document(
        self,
        document_id: int,
        owner_id: int,
        restore_request: DocumentRestoreRequest,
    ) -> Dict[str, Any]:
        document = ensure_owned_resource(
            self._document_repo.get_by_id(document_id), owner_id, resource_name="Document"
        )
        if not document.is_deleted:
            raise BadRequestError("Document is not in trash")

        if restore_request.folder_id is not None:
            self._get_owned_active_folder(restore_request.folder_id, owner_id)
            target_folder_id: Optional[int] = restore_request.folder_id
        elif document.folder_id is not None:
            # Verify original folder is still active; if trashed/missing, restore to root
            orig_folder = self._folder_repo.get_active(document.folder_id)
            target_folder_id = (
                orig_folder.id if (orig_folder and orig_folder.owner_id == owner_id) else None
            )
        else:
            target_folder_id = None

        if self._document_repo.check_name_exists(
            document.original_name,
            owner_id,
            target_folder_id,
            exclude_document_id=document_id,
        ):
            raise ConflictError(
                f"File '{document.original_name}' already exists in the restore destination"
            )

        self._document_repo.restore(document, target_folder_id, set_folder=True)
        return {
            "message": f"Document '{document.original_name}' restored successfully",
            "document_id": document_id,
            "folder_id": target_folder_id,
            "restored_at": utc_now().isoformat(),
        }

    def cleanup_expired_documents(
        self,
        *,
        owner_id: int,
        days: int = DEFAULT_TRASH_RETENTION_DAYS,
    ) -> Dict[str, Any]:
        """Permanently delete expired trash documents owned by owner_id in bounded batches."""
        safe_days = max(1, min(int(days), MAX_TRASH_RETENTION_DAYS))
        expired_documents = self._document_repo.list_expired(
            days=safe_days, owner_id=owner_id, limit=TRASH_EMPTY_BATCH_SIZE
        )
        deleted_files: List[Dict[str, Any]] = []
        file_paths_to_remove: List[str] = []
        doc_ids: List[int] = []

        for doc in expired_documents:
            doc_ids.append(doc.id)
            if doc.file_path:
                file_paths_to_remove.append(doc.file_path)
            deleted_files.append(
                {
                    "id": doc.id,
                    "filename": doc.original_name,
                    "deleted_at": doc.deleted_at.isoformat() if doc.deleted_at else None,
                }
            )

        if doc_ids:
            self._document_repo.bulk_hard_delete_by_ids(
                doc_ids, owner_id=owner_id, commit=True
            )
            for path in set(file_paths_to_remove):
                delete_file(path)

        return {
            "message": f"Deleted {len(deleted_files)} expired documents",
            "deleted_count": len(deleted_files),
            "deleted_files": deleted_files,
            "cleanup_date": utc_now().isoformat(),
        }

    def move_document_to_folder(
        self,
        document_id: int,
        owner_id: int,
        folder_id: Optional[int],
    ) -> Dict[str, Any]:
        document = self._get_owned_active_document(document_id, owner_id)
        target_folder = self._get_owned_active_folder(folder_id, owner_id)

        if self._document_repo.check_name_exists(
            document.original_name,
            owner_id,
            folder_id,
            exclude_document_id=document_id,
        ):
            raise ConflictError(
                f"File '{document.original_name}' already exists in the destination folder"
            )

        old_folder_id = document.folder_id
        self._document_repo.move_to_folder(document, folder_id)
        folder_name = target_folder.name if target_folder else "Root"

        return {
            "message": f"Document '{document.original_name}' moved to '{folder_name}'",
            "document_id": document_id,
            "old_folder_id": old_folder_id,
            "new_folder_id": folder_id,
            "moved_at": utc_now().isoformat(),
        }
