"""Dashboard statistics and time-series chart service (locale-neutral labels + ACTIVITY support)."""

from datetime import datetime, timedelta
from typing import List, Optional, Tuple

from core.constants import (
    CHART_COLOR_PRIMARY_BG,
    CHART_COLOR_PRIMARY_BORDER,
    CHART_COLOR_SUCCESS_BG,
    CHART_COLOR_SUCCESS_BORDER,
    DAYS_PER_MONTH,
    DAYS_PER_WEEK,
    DEFAULT_STATS_DAYS,
    MAX_STATS_DAYS,
    MONTHLY_STATS_PERIODS,
    WEEKLY_STATS_PERIODS,
    ChartType,
    StatsPeriod,
)
from core.exceptions import BadRequestError
from repositories.interfaces.stats_repository_interface import StatsRepositoryInterface
from schemas.stats import (
    ActivityStatsResponse,
    ChartDataResponse,
    DocumentStatsResponse,
    EventStatsResponse,
    StatsResponse,
)
from services.interfaces.stats_service_interface import StatsServiceInterface
from utils.datetime_utils import to_utc, utc_day_bounds, utc_now


def _build_time_buckets(
    period: StatsPeriod, now: datetime
) -> Tuple[List[str], List[Tuple[datetime, datetime]], datetime]:
    """Generate locale-neutral period labels and (start, end) UTC windows cleanly."""
    if period == StatsPeriod.WEEK:
        periods_count = WEEKLY_STATS_PERIODS
        span_days = DAYS_PER_WEEK
        label_prefix = "W"
    else:
        periods_count = MONTHLY_STATS_PERIODS
        span_days = DAYS_PER_MONTH
        label_prefix = "M"

    labels: List[str] = []
    windows: List[Tuple[datetime, datetime]] = []
    for i in range(periods_count - 1, -1, -1):
        end_date = now - timedelta(days=i * span_days)
        start_date = end_date - timedelta(days=span_days)
        labels.append(f"{label_prefix}{periods_count - i}")
        windows.append((start_date, end_date))

    earliest = windows[0][0]
    return labels, windows, earliest


def _bucket_timestamps(
    timestamps: List[datetime], windows: List[Tuple[datetime, datetime]]
) -> List[int]:
    counts = [0] * len(windows)
    last_idx = len(windows) - 1
    for raw_ts in timestamps:
        ts = to_utc(raw_ts)
        for idx, (start_dt, end_dt) in enumerate(windows):
            if idx == last_idx:
                in_bucket = start_dt <= ts <= end_dt
            else:
                in_bucket = start_dt <= ts < end_dt
            if in_bucket:
                counts[idx] += 1
                break
    return counts


class StatsService(StatsServiceInterface):
    def __init__(self, stats_repo: StatsRepositoryInterface) -> None:
        self._stats_repo = stats_repo

    def get_overview_stats(self, owner_id: int) -> StatsResponse:
        now = utc_now()
        today_start, next_day_start = utc_day_bounds(now)
        week_ago = now - timedelta(days=DAYS_PER_WEEK)
        two_weeks_ago = now - timedelta(days=DAYS_PER_WEEK * 2)

        counts = self._stats_repo.get_overview_counts(
            owner_id,
            now=now,
            today_start=today_start,
            today_end=next_day_start,
            week_ago=week_ago,
            two_weeks_ago=two_weeks_ago,
        )

        docs_this_week = counts["documents_this_week"]
        docs_last_week = counts["documents_last_week"]
        if docs_last_week > 0:
            growth = ((docs_this_week - docs_last_week) / docs_last_week) * 100.0
        else:
            growth = 100.0 if docs_this_week > 0 else 0.0

        return StatsResponse(
            documents=counts["documents"],
            ready_documents=counts.get("ready_documents", 0),
            events=counts["events"],
            events_today=counts["events_today"],
            upcoming_events=counts["upcoming_events"],
            notifications=counts["notifications"],
            unread_notifications=counts["unread_notifications"],
            documents_this_week=docs_this_week,
            documents_last_week=docs_last_week,
            document_growth=round(growth, 2),
        )

    def get_document_stats(
        self,
        owner_id: int,
        period: StatsPeriod = StatsPeriod.WEEK,
        *,
        reference_time: Optional[datetime] = None,
    ) -> DocumentStatsResponse:
        now = to_utc(reference_time) if reference_time is not None else utc_now()
        labels, windows, earliest = _build_time_buckets(period, now)
        timestamps = self._stats_repo.get_document_timestamps_since(
            owner_id, earliest, until=now
        )
        data = _bucket_timestamps(timestamps, windows)
        return DocumentStatsResponse(
            labels=labels,
            data=data,
            total=sum(data),
            period=period.value,
        )

    def get_event_stats(
        self,
        owner_id: int,
        period: StatsPeriod = StatsPeriod.WEEK,
        *,
        reference_time: Optional[datetime] = None,
    ) -> EventStatsResponse:
        now = to_utc(reference_time) if reference_time is not None else utc_now()
        labels, windows, earliest = _build_time_buckets(period, now)
        timestamps = self._stats_repo.get_event_timestamps_since(
            owner_id, earliest, until=now
        )
        data = _bucket_timestamps(timestamps, windows)
        return EventStatsResponse(
            labels=labels,
            data=data,
            total=sum(data),
            period=period.value,
        )

    def get_activity_stats(
        self, owner_id: int, days: int = DEFAULT_STATS_DAYS
    ) -> ActivityStatsResponse:
        safe_days = max(1, min(int(days), MAX_STATS_DAYS))
        since = utc_now() - timedelta(days=safe_days)
        new_docs, new_events, new_notifs = self._stats_repo.get_activity_counts_since(
            owner_id, since
        )
        return ActivityStatsResponse(
            new_documents=new_docs,
            new_events=new_events,
            new_notifications=new_notifs,
            period_days=safe_days,
        )

    def get_chart_data(
        self,
        owner_id: int,
        chart_type: ChartType,
        period: StatsPeriod = StatsPeriod.WEEK,
    ) -> ChartDataResponse:
        if chart_type == ChartType.EVENTS:
            event_stats = self.get_event_stats(owner_id, period)
            return ChartDataResponse(
                labels=event_stats.labels,
                datasets=[
                    {
                        "label": ChartType.EVENTS.value,
                        "data": event_stats.data,
                        "backgroundColor": CHART_COLOR_PRIMARY_BG,
                        "borderColor": CHART_COLOR_PRIMARY_BORDER,
                        "borderWidth": 2,
                    }
                ],
                chart_type=chart_type.value,
                period=period.value,
            )

        if chart_type == ChartType.DOCUMENTS:
            doc_stats = self.get_document_stats(owner_id, period)
            return ChartDataResponse(
                labels=doc_stats.labels,
                datasets=[
                    {
                        "label": ChartType.DOCUMENTS.value,
                        "data": doc_stats.data,
                        "backgroundColor": CHART_COLOR_SUCCESS_BG,
                        "borderColor": CHART_COLOR_SUCCESS_BORDER,
                        "borderWidth": 2,
                    }
                ],
                chart_type=chart_type.value,
                period=period.value,
            )

        if chart_type == ChartType.ACTIVITY:
            snapshot_now = utc_now()
            doc_stats = self.get_document_stats(
                owner_id, period, reference_time=snapshot_now
            )
            event_stats = self.get_event_stats(
                owner_id, period, reference_time=snapshot_now
            )
            return ChartDataResponse(
                labels=doc_stats.labels,
                datasets=[
                    {
                        "label": ChartType.DOCUMENTS.value,
                        "data": doc_stats.data,
                        "backgroundColor": CHART_COLOR_SUCCESS_BG,
                        "borderColor": CHART_COLOR_SUCCESS_BORDER,
                        "borderWidth": 2,
                    },
                    {
                        "label": ChartType.EVENTS.value,
                        "data": event_stats.data,
                        "backgroundColor": CHART_COLOR_PRIMARY_BG,
                        "borderColor": CHART_COLOR_PRIMARY_BORDER,
                        "borderWidth": 2,
                    },
                ],
                chart_type=chart_type.value,
                period=period.value,
            )

        raise BadRequestError(f"Unsupported chart_type: {chart_type.value}")
