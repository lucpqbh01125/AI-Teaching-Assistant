"""Trash bulk permanent deletion and empty-trash logic with recursive file cleanup."""

import logging
from collections import defaultdict, deque
from typing import Any, Dict, List, Set

from core.constants import TrashItemType
from repositories.interfaces.document_repository_interface import DocumentRepositoryInterface
from repositories.interfaces.folder_repository_interface import FolderRepositoryInterface
from schemas.trash import (
    BulkHardDeleteRequest,
    BulkHardDeleteResponse,
    DeletedItemInfo,
    FailedItemInfo,
)
from services.interfaces.trash_service_interface import TrashServiceInterface
from utils.datetime_utils import utc_now
from utils.file_handler import delete_file

logger = logging.getLogger(__name__)


class TrashService(TrashServiceInterface):
    def __init__(
        self,
        document_repo: DocumentRepositoryInterface,
        folder_repo: FolderRepositoryInterface,
    ) -> None:
        self._document_repo = document_repo
        self._folder_repo = folder_repo

    def _expand_descendant_folder_ids(
        self, root_ids: Set[int], owner_id: int
    ) -> Set[int]:
        if not root_ids:
            return set()
        all_folders = self._folder_repo.list_all_by_owner(owner_id)
        children_map: Dict[int | None, List[int]] = defaultdict(list)
        for f in all_folders:
            children_map[f.parent_id].append(f.id)

        expanded: Set[int] = set()
        queue = deque(root_ids)
        while queue:
            fid = queue.popleft()
            if fid in expanded:
                continue
            expanded.add(fid)
            for child_id in children_map.get(fid, []):
                if child_id not in expanded:
                    queue.append(child_id)
        return expanded

    def bulk_hard_delete_trash_items(
        self,
        owner_id: int,
        delete_request: BulkHardDeleteRequest,
    ) -> BulkHardDeleteResponse:
        """
        Permanently delete documents and folders from trash in a single DB transaction.
        Collects all nested descendant files BEFORE ORM deletion and removes physical files
        only after DB commit succeeds.
        """
        # Deduplicate requested items up front so counts remain exact
        unique_items = []
        seen_keys = set()
        for item in delete_request.items:
            key = (item.type, item.id)
            if key not in seen_keys:
                seen_keys.add(key)
                unique_items.append(item)

        doc_ids = [
            item.id for item in unique_items if item.type == TrashItemType.DOCUMENT.value
        ]
        folder_ids = [
            item.id for item in unique_items if item.type == TrashItemType.FOLDER.value
        ]

        found_docs = self._document_repo.get_trash_by_ids(doc_ids, owner_id)
        found_folders = self._folder_repo.get_trash_by_ids(folder_ids, owner_id)

        # Expand all descendant folders BEFORE deleting anything so cascade won't hide files
        expanded_folder_ids = self._expand_descendant_folder_ids(
            set(found_folders.keys()), owner_id
        )

        file_paths_to_remove: List[str] = []
        if expanded_folder_ids:
            nested_docs = self._document_repo.list_in_folders(
                list(expanded_folder_ids), owner_id=owner_id
            )
            file_paths_to_remove.extend(
                doc.file_path for doc in nested_docs if doc.file_path
            )

        deleted_items: List[DeletedItemInfo] = []
        failed_items: List[FailedItemInfo] = []

        # Determine which found folders are covered by an ancestor folder also in found_folders
        covered_child_folders: Set[int] = set()
        for fid, folder in found_folders.items():
            if folder.parent_id in expanded_folder_ids:
                covered_child_folders.add(fid)

        for item in unique_items:
            if item.type == TrashItemType.DOCUMENT.value:
                doc = found_docs.get(item.id)
                if doc is None:
                    failed_items.append(
                        FailedItemInfo(
                            id=item.id,
                            type=item.type,
                            reason="Document not found in trash or access denied",
                        )
                    )
                    continue
                if doc.file_path:
                    file_paths_to_remove.append(doc.file_path)
                deleted_items.append(
                    DeletedItemInfo(
                        id=doc.id,
                        type="document",
                        name=doc.original_name,
                        deleted_at=doc.deleted_at or utc_now(),
                    )
                )
                # Skip explicit ORM delete if parent folder is already being deleted via cascade
                if doc.folder_id not in expanded_folder_ids:
                    self._document_repo.delete(doc, commit=False)

            elif item.type == TrashItemType.FOLDER.value:
                folder = found_folders.get(item.id)
                if folder is None:
                    failed_items.append(
                        FailedItemInfo(
                            id=item.id,
                            type=item.type,
                            reason="Folder not found in trash or access denied",
                        )
                    )
                    continue
                deleted_items.append(
                    DeletedItemInfo(
                        id=folder.id,
                        type="folder",
                        name=folder.name,
                        deleted_at=folder.deleted_at or utc_now(),
                    )
                )
                if folder.id not in covered_child_folders:
                    self._folder_repo.delete(folder, commit=False)

        if deleted_items:
            self._document_repo.commit()
            for path in set(file_paths_to_remove):
                delete_file(path)

        total_requested = len(unique_items)
        total_deleted = len(deleted_items)
        total_failed = len(failed_items)

        if total_deleted == total_requested:
            message = f"Permanently deleted all {total_deleted} items from trash"
        elif total_deleted > 0:
            message = f"Permanently deleted {total_deleted}/{total_requested} items from trash"
        else:
            message = "No items were deleted"

        return BulkHardDeleteResponse(
            message=message,
            total_requested=total_requested,
            successfully_deleted=total_deleted,
            failed_to_delete=total_failed,
            deleted_items=deleted_items,
            failed_items=failed_items,
            operation_completed_at=utc_now(),
        )

    def empty_trash(self, owner_id: int) -> Dict[str, Any]:
        """Permanently delete every trashed folder and document owned by owner_id."""
        trashed_folders = self._folder_repo.list_trash_by_owner(owner_id, skip=0, limit=10_000)
        trashed_docs = self._document_repo.list_trash_by_owner(owner_id, skip=0, limit=10_000)

        trashed_folder_ids = {f.id for f in trashed_folders}
        expanded_folder_ids = self._expand_descendant_folder_ids(trashed_folder_ids, owner_id)

        file_paths = [d.file_path for d in trashed_docs if d.file_path]
        if expanded_folder_ids:
            nested_docs = self._document_repo.list_in_folders(
                list(expanded_folder_ids), owner_id=owner_id
            )
            file_paths.extend(d.file_path for d in nested_docs if d.file_path)

        # Delete top-level trashed folders (ORM cascade removes nested children)
        for folder in trashed_folders:
            if folder.parent_id not in expanded_folder_ids:
                self._folder_repo.delete(folder, commit=False)

        # Delete standalone trashed docs not inside a trashed folder
        for doc in trashed_docs:
            if doc.folder_id not in expanded_folder_ids:
                self._document_repo.delete(doc, commit=False)

        if trashed_folders or trashed_docs:
            self._document_repo.commit()
            for path in set(file_paths):
                delete_file(path)

        return {
            "message": "Trash emptied successfully",
            "deleted_folders": len(trashed_folders),
            "deleted_documents": len(trashed_docs),
            "emptied_at": utc_now().isoformat(),
        }
