"""Statistics and Chart routes delegating to StatsServiceInterface."""

from fastapi import APIRouter, Depends, Query

from core.constants import (
    DEFAULT_STATS_DAYS,
    MAX_STATS_DAYS,
    ChartType,
    StatsPeriod,
)
from dependencies.deps import get_current_user
from dependencies.services import get_stats_service
from models.user import User
from schemas.stats import (
    ActivityStatsResponse,
    ChartDataResponse,
    DocumentStatsResponse,
    EventStatsResponse,
    StatsResponse,
)
from services.interfaces import StatsServiceInterface

router = APIRouter()


@router.get("/health")
def stats_health_check(
    _: User = Depends(get_current_user),
):
    return {"status": "ok", "message": "Stats API is working"}


@router.get("/", response_model=StatsResponse)
def get_stats(
    stats_service: StatsServiceInterface = Depends(get_stats_service),
    current_user: User = Depends(get_current_user),
):
    return stats_service.get_overview_stats(current_user.id)


@router.get("/documents", response_model=DocumentStatsResponse)
def get_document_stats(
    period: StatsPeriod = Query(default=StatsPeriod.WEEK),
    stats_service: StatsServiceInterface = Depends(get_stats_service),
    current_user: User = Depends(get_current_user),
):
    return stats_service.get_document_stats(current_user.id, period)


@router.get("/events", response_model=EventStatsResponse)
def get_event_stats(
    period: StatsPeriod = Query(default=StatsPeriod.WEEK),
    stats_service: StatsServiceInterface = Depends(get_stats_service),
    current_user: User = Depends(get_current_user),
):
    return stats_service.get_event_stats(current_user.id, period)


@router.get("/activity", response_model=ActivityStatsResponse)
def get_activity_stats(
    days: int = Query(default=DEFAULT_STATS_DAYS, ge=1, le=MAX_STATS_DAYS),
    stats_service: StatsServiceInterface = Depends(get_stats_service),
    current_user: User = Depends(get_current_user),
):
    return stats_service.get_activity_stats(current_user.id, days)


@router.get("/chart-data", response_model=ChartDataResponse)
def get_chart_data(
    chart_type: ChartType = Query(default=ChartType.EVENTS),
    period: StatsPeriod = Query(default=StatsPeriod.WEEK),
    stats_service: StatsServiceInterface = Depends(get_stats_service),
    current_user: User = Depends(get_current_user),
):
    return stats_service.get_chart_data(current_user.id, chart_type, period)
