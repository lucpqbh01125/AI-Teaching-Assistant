"""Statistics and analytics service contract."""

from abc import ABC, abstractmethod

from core.constants import DEFAULT_STATS_DAYS, ChartType, StatsPeriod
from schemas.stats import (
    ActivityStatsResponse,
    ChartDataResponse,
    DocumentStatsResponse,
    EventStatsResponse,
    StatsResponse,
)


class StatsServiceInterface(ABC):
    @abstractmethod
    def get_overview_stats(self, owner_id: int) -> StatsResponse:
        raise NotImplementedError

    @abstractmethod
    def get_document_stats(
        self, owner_id: int, period: StatsPeriod = StatsPeriod.WEEK
    ) -> DocumentStatsResponse:
        raise NotImplementedError

    @abstractmethod
    def get_event_stats(
        self, owner_id: int, period: StatsPeriod = StatsPeriod.WEEK
    ) -> EventStatsResponse:
        raise NotImplementedError

    @abstractmethod
    def get_activity_stats(
        self, owner_id: int, days: int = DEFAULT_STATS_DAYS
    ) -> ActivityStatsResponse:
        raise NotImplementedError

    @abstractmethod
    def get_chart_data(
        self,
        owner_id: int,
        chart_type: ChartType,
        period: StatsPeriod = StatsPeriod.WEEK,
    ) -> ChartDataResponse:
        raise NotImplementedError
