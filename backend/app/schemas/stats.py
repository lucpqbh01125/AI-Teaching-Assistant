"""Pydantic schemas for Statistics and Chart endpoints."""

from typing import Any, Dict, List

from pydantic import BaseModel, ConfigDict


class StatsResponse(BaseModel):
    documents: int
    ready_documents: int = 0
    events: int
    events_today: int
    upcoming_events: int
    notifications: int
    unread_notifications: int
    documents_this_week: int
    documents_last_week: int
    document_growth: float

    model_config = ConfigDict(from_attributes=True)


class DocumentStatsResponse(BaseModel):
    labels: List[str]
    data: List[int]
    total: int
    period: str

    model_config = ConfigDict(from_attributes=True)


class EventStatsResponse(BaseModel):
    labels: List[str]
    data: List[int]
    total: int
    period: str

    model_config = ConfigDict(from_attributes=True)


class ActivityStatsResponse(BaseModel):
    new_documents: int
    new_events: int
    new_notifications: int
    period_days: int

    model_config = ConfigDict(from_attributes=True)


class ChartDataResponse(BaseModel):
    labels: List[str]
    datasets: List[Dict[str, Any]]
    chart_type: str
    period: str

    model_config = ConfigDict(from_attributes=True)
