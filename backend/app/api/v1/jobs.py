"""Processing-job listing and retrieval API endpoints."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db_session
from app.models.processing_job import JobStatus, JobTaskType
from app.schemas.common import PaginationMeta
from app.schemas.processing_job import ProcessingJobListResponse, ProcessingJobRead
from app.services.processing_job_service import ProcessingJobService

router = APIRouter(prefix="/jobs", tags=["jobs"])


def _get_job_service() -> ProcessingJobService:
    return ProcessingJobService()


@router.get(
    "",
    response_model=ProcessingJobListResponse,
    summary="List processing jobs",
)
def list_jobs(
    session: Annotated[Session, Depends(get_db_session)],
    service: Annotated[ProcessingJobService, Depends(_get_job_service)],
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
    document_id: Annotated[str | None, Query(min_length=1, max_length=36)] = None,
    status: Annotated[JobStatus | None, Query()] = None,
    task_type: Annotated[JobTaskType | None, Query()] = None,
) -> ProcessingJobListResponse:
    """Return a paginated list of processing job records."""
    items, total = service.list_jobs(
        session,
        limit=limit,
        offset=offset,
        document_id=document_id,
        status=status,
        task_type=task_type,
    )
    return ProcessingJobListResponse(
        items=[ProcessingJobRead.model_validate(item) for item in items],
        pagination=PaginationMeta(total=total, limit=limit, offset=offset),
    )


@router.get(
    "/{job_id}",
    response_model=ProcessingJobRead,
    summary="Get processing job details by ID",
)
def get_job(
    job_id: str,
    session: Annotated[Session, Depends(get_db_session)],
    service: Annotated[ProcessingJobService, Depends(_get_job_service)],
) -> ProcessingJobRead:
    """Retrieve a single processing job record."""
    job = service.get_job(session, job_id)
    return ProcessingJobRead.model_validate(job)

