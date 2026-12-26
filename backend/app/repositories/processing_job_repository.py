"""SQLAlchemy repository for ProcessingJob records."""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.processing_job import JobStatus, JobTaskType, ProcessingJob


class ProcessingJobRepository:
    """Data-access operations for ProcessingJob entities."""

    def create(
        self,
        session: Session,
        *,
        document_id: str,
        task_type: JobTaskType,
        status: JobStatus = JobStatus.PENDING,
    ) -> ProcessingJob:
        job = ProcessingJob(
            document_id=document_id,
            task_type=task_type.value,
            status=status.value,
        )
        session.add(job)
        session.commit()
        session.refresh(job)
        return job

    def get_by_id(self, session: Session, job_id: str) -> ProcessingJob | None:
        return session.get(ProcessingJob, job_id)

    def list_paginated(
        self,
        session: Session,
        *,
        limit: int = 20,
        offset: int = 0,
        document_id: str | None = None,
        status: str | None = None,
        task_type: str | None = None,
    ) -> tuple[list[ProcessingJob], int]:
        filters = []
        if document_id is not None:
            filters.append(ProcessingJob.document_id == document_id)
        if status is not None:
            filters.append(ProcessingJob.status == status)
        if task_type is not None:
            filters.append(ProcessingJob.task_type == task_type)

        count_stmt = select(func.count(ProcessingJob.id)).where(*filters)
        total = int(session.execute(count_stmt).scalar_one())

        items_stmt = (
            select(ProcessingJob)
            .where(*filters)
            .order_by(ProcessingJob.created_at.desc(), ProcessingJob.id.asc())
            .limit(limit)
            .offset(offset)
        )
        items = list(session.execute(items_stmt).scalars().all())
        return items, total

    def update_state(
        self,
        session: Session,
        job: ProcessingJob,
        *,
        status: JobStatus,
        error_details: str | None = None,
        started_at: datetime | None = None,
        completed_at: datetime | None = None,
        increment_retry: bool = False,
    ) -> ProcessingJob:
        job.status = status.value
        job.error_details = error_details
        if started_at is not None:
            job.started_at = started_at
        if completed_at is not None:
            job.completed_at = completed_at
        elif status == JobStatus.PENDING:
            job.started_at = None
            job.completed_at = None
        if increment_retry:
            job.retry_count += 1
        job.updated_at = datetime.now(UTC)
        session.add(job)
        session.commit()
        session.refresh(job)
        return job

