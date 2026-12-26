"""Pydantic schemas for ProcessingJob API responses."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.processing_job import JobStatus, JobTaskType
from app.schemas.common import PaginationMeta


class ProcessingJobRead(BaseModel):
    """Public representation of a persisted ProcessingJob record."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    document_id: str
    status: JobStatus
    task_type: JobTaskType
    retry_count: int
    error_details: str | None
    started_at: datetime | None
    completed_at: datetime | None
    created_at: datetime
    updated_at: datetime


class ProcessingJobListResponse(BaseModel):
    """Paginated ProcessingJob list response."""

    items: list[ProcessingJobRead]
    pagination: PaginationMeta

