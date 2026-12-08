"""Folder contents service contract."""

from abc import ABC, abstractmethod
from typing import Optional, Union

from core.constants import DEFAULT_LIMIT, DEFAULT_SKIP, FilterBy, SortBy
from schemas.folder import FolderContentResponse


class FolderContentServiceInterface(ABC):
    @abstractmethod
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
        raise NotImplementedError
