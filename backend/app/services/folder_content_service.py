"""Folder contents listing with batch aggregation (eliminates N+1 and recursive query storms)."""

from collections import defaultdict
from typing import Dict, List, Optional, Union

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP, FilterBy, SortBy, TrashItemType
from core.exceptions import ensure_owned_resource
from repositories.base_repository import clamp_pagination
from repositories.interfaces.document_repository_interface import DocumentRepositoryInterface
from repositories.interfaces.folder_repository_interface import FolderRepositoryInterface
from schemas.folder import FolderContentItem, FolderContentResponse, FolderResponse
from services.interfaces.folder_content_service_interface import (
    FolderContentServiceInterface,
)
from utils.datetime_utils import to_utc
from utils.file_handler import format_file_size, get_file_extension, get_file_type_label


def _compute_recursive_folder_sizes(
    children_map: Dict[Optional[int], List[int]],
    direct_sizes: Dict[int, int],
) -> Dict[int, int]:
    """Compute cumulative subtree size for each folder in O(N) with cycle protection."""
    memo: Dict[int, int] = {}

    def dfs(fid: int, visiting: set) -> int:
        if fid in memo:
            return memo[fid]
        if fid in visiting:
            return 0
        visiting.add(fid)
        total = direct_sizes.get(fid, 0)
        for child_id in children_map.get(fid, []):
            total += dfs(child_id, visiting)
        visiting.remove(fid)
        memo[fid] = total
        return total

    all_ids = set(direct_sizes.keys())
    for child_ids in children_map.values():
        all_ids.update(child_ids)

    for fid in all_ids:
        dfs(fid, set())
    return memo


def _apply_sorting(
    items: List[FolderContentItem], sort_by: Union[SortBy, str]
) -> List[FolderContentItem]:
    key = sort_by.value if isinstance(sort_by, SortBy) else str(sort_by).strip().lower()

    if key == SortBy.NAME_ASC.value:
        return sorted(items, key=lambda x: x.name.lower())
    if key == SortBy.NAME_DESC.value:
        return sorted(items, key=lambda x: x.name.lower(), reverse=True)
    if key == SortBy.SIZE_ASC.value:
        return sorted(items, key=lambda x: (x.size or x.total_size or 0))
    if key == SortBy.SIZE_DESC.value:
        return sorted(items, key=lambda x: (x.size or x.total_size or 0), reverse=True)
    if key == SortBy.DATE_ASC.value:
        return sorted(items, key=lambda x: to_utc(x.created_at))
    if key == SortBy.TYPE_ASC.value:
        return sorted(items, key=lambda x: (x.type, x.name.lower()))
    if key == SortBy.TYPE_DESC.value:
        return sorted(items, key=lambda x: (x.type, x.name.lower()), reverse=True)
    return sorted(items, key=lambda x: to_utc(x.created_at), reverse=True)


def _apply_filtering(
    items: List[FolderContentItem], filter_by: Union[FilterBy, str]
) -> List[FolderContentItem]:
    key = filter_by.value if isinstance(filter_by, FilterBy) else str(filter_by).lower()

    if key == FilterBy.ALL.value:
        return items
    if key in (FilterBy.FOLDERS.value, FilterBy.FOLDER.value):
        return [item for item in items if item.type == "folder"]
    if key == FilterBy.DOCUMENTS.value:
        return [item for item in items if item.type == "document"]

    target_upper = key.upper()
    return [
        item
        for item in items
        if item.type == "document"
        and (item.file_type == target_upper or item.extension == key)
    ]


def _apply_search(
    items: List[FolderContentItem], search: Optional[str]
) -> List[FolderContentItem]:
    if not search or not search.strip():
        return items
    needle = search.strip().lower()
    return [item for item in items if needle in item.name.lower()]


class FolderContentService(FolderContentServiceInterface):
    def __init__(
        self,
        folder_repo: FolderRepositoryInterface,
        document_repo: DocumentRepositoryInterface,
    ) -> None:
        self._folder_repo = folder_repo
        self._document_repo = document_repo

    def get_folder_contents(
        self,
        owner_id: int,
        folder_id: Optional[int] = None,
        skip: int = DEFAULT_SKIP,
        limit: int = DEFAULT_LIMIT,
        sort_by: Union[SortBy, str] = SortBy.DATE_DESC,
        filter_by: Union[FilterBy, str] = FilterBy.ALL,
        search: Optional[str] = None,
    ) -> FolderContentResponse:
        """List folders and documents inside a folder using constant-count batch queries."""
        folder_info: Optional[FolderResponse] = None
        if folder_id is not None:
            current_folder = ensure_owned_resource(
                self._folder_repo.get_active(folder_id), owner_id, resource_name="Folder"
            )
        else:
            current_folder = None

        all_folders = self._folder_repo.list_all_active_by_owner(owner_id)
        doc_counts = self._folder_repo.get_document_counts_by_folder(
            owner_id, is_deleted=False
        )
        sub_counts = self._folder_repo.get_subfolder_counts_by_parent(
            owner_id, is_deleted=False
        )
        direct_sizes = self._folder_repo.get_document_sizes_by_folder(owner_id)

        children_id_map: Dict[Optional[int], List[int]] = defaultdict(list)
        direct_subfolders = []
        for folder in all_folders:
            children_id_map[folder.parent_id].append(folder.id)
            if folder.parent_id == folder_id:
                direct_subfolders.append(folder)

        recursive_sizes = _compute_recursive_folder_sizes(children_id_map, direct_sizes)

        if current_folder is not None:
            folder_info = FolderResponse.model_validate(current_folder).model_copy(
                update={
                    "document_count": doc_counts.get(current_folder.id, 0),
                    "subfolder_count": sub_counts.get(current_folder.id, 0),
                }
            )

        filter_key = (
            filter_by.value if isinstance(filter_by, FilterBy) else str(filter_by).strip().lower()
        )
        documents = (
            []
            if filter_key in (FilterBy.FOLDERS.value, FilterBy.FOLDER.value)
            else self._document_repo.list_by_owner(
                owner_id, skip=0, limit=10000, folder_id=folder_id, load_folder=False
            )
        )

        items: List[FolderContentItem] = []

        for folder in direct_subfolders:
            total_size = recursive_sizes.get(folder.id, 0)
            items.append(
                FolderContentItem(
                    id=folder.id,
                    name=folder.name,
                    type=TrashItemType.FOLDER.value,
                    document_count=doc_counts.get(folder.id, 0),
                    subfolder_count=sub_counts.get(folder.id, 0),
                    total_size=total_size,
                    total_size_formatted=format_file_size(total_size),
                    created_at=folder.created_at,
                    updated_at=folder.updated_at,
                )
            )

        for doc in documents:
            display_name = doc.original_name or doc.filename
            extension = get_file_extension(display_name).lstrip(".")
            file_type = get_file_type_label(display_name)
            items.append(
                FolderContentItem(
                    id=doc.id,
                    name=display_name,
                    type=TrashItemType.DOCUMENT.value,
                    size=doc.file_size,
                    size_formatted=format_file_size(doc.file_size),
                    file_type=file_type,
                    extension=extension,
                    status=doc.status,
                    created_at=doc.created_at,
                    updated_at=doc.updated_at,
                )
            )

        items = _apply_search(items, search)
        items = _apply_filtering(items, filter_by)
        total_items = len(items)
        items = _apply_sorting(items, sort_by)
        safe_skip, safe_limit = clamp_pagination(skip, limit)
        paginated_items = items[safe_skip : safe_skip + safe_limit]

        return FolderContentResponse(
            total=total_items,
            items=paginated_items,
            folder_info=folder_info,
        )
