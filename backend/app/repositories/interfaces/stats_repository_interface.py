"""Statistics aggregation repository contract."""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Dict, List, Optional, Tuple


class StatsRepositoryInterface(ABC):
    @abstractmethod
    def get_overview_counts(
        self,
        owner_id: int,
        *,
        now: datetime,
        today_start: datetime,
        today_end: datetime,
        week_ago: datetime,
        two_weeks_ago: datetime,
    ) -> Dict[str, int]:
        raise NotImplementedError

    @abstractmethod
    def get_document_timestamps_since(
        self, owner_id: int, since: datetime, *, until: Optional[datetime] = None
    ) -> List[datetime]:
        raise NotImplementedError

    @abstractmethod
    def get_event_timestamps_since(
        self, owner_id: int, since: datetime, *, until: Optional[datetime] = None
    ) -> List[datetime]:
        raise NotImplementedError

    @abstractmethod
    def get_activity_counts_since(
        self, owner_id: int, since: datetime
    ) -> Tuple[int, int, int]:
        raise NotImplementedError
