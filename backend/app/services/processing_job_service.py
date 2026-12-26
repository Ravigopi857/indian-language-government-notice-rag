"""Database-backed ProcessingJob management service."""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.models.processing_job import JobStatus, JobTaskType, ProcessingJob
from app.repositories.document_repository import DocumentRepository
from app.repositories.processing_job_repository import ProcessingJobRepository


class ProcessingJobService:
    """Manage lightweight processing-job lifecycle transitions in SQL."""

    def __init__(
        self,
        job_repository: ProcessingJobRepository | None = None,
        document_repository: DocumentRepository | None = None,
    ) -> None:
        self._jobs = job_repository or ProcessingJobRepository()
        self._documents = document_repository or DocumentRepository()

    def create_job(
        self,
        session: Session,
        *,
        document_id: str,
        task_type: JobTaskType,
    ) -> ProcessingJob:
        if self._documents.get_by_id(session, document_id) is None:
            raise NotFoundError(
                f"Cannot create job for missing document '{document_id}'.",
                details={"document_id": document_id},
            )
        return self._jobs.create(session, document_id=document_id, task_type=task_type)

    def get_job(self, session: Session, job_id: str) -> ProcessingJob:
        job = self._jobs.get_by_id(session, job_id)
        if job is None:
            raise NotFoundError(
                f"Processing job '{job_id}' was not found.",
                details={"job_id": job_id},
            )
        return job

    def list_jobs(
        self,
        session: Session,
        *,
        limit: int = 20,
        offset: int = 0,
        document_id: str | None = None,
        status: JobStatus | None = None,
        task_type: JobTaskType | None = None,
    ) -> tuple[list[ProcessingJob], int]:
        return self._jobs.list_paginated(
            session,
            limit=limit,
            offset=offset,
            document_id=document_id,
            status=status.value if status is not None else None,
            task_type=task_type.value if task_type is not None else None,
        )

    def start_job(self, session: Session, job_id: str) -> ProcessingJob:
        job = self.get_job(session, job_id)
        if job.status != JobStatus.PENDING.value:
            raise ConflictError(
                f"Only pending jobs can start (current status: '{job.status}').",
                details={"job_id": job_id, "status": job.status},
            )
        return self._jobs.update_state(
            session,
            job,
            status=JobStatus.RUNNING,
            started_at=datetime.now(UTC),
        )

    def complete_job(self, session: Session, job_id: str) -> ProcessingJob:
        job = self.get_job(session, job_id)
        if job.status != JobStatus.RUNNING.value:
            raise ConflictError(
                f"Only running jobs can complete (current status: '{job.status}').",
                details={"job_id": job_id, "status": job.status},
            )
        return self._jobs.update_state(
            session,
            job,
            status=JobStatus.COMPLETED,
            completed_at=datetime.now(UTC),
        )

    def fail_job(self, session: Session, job_id: str, *, error_details: str) -> ProcessingJob:
        job = self.get_job(session, job_id)
        if job.status not in {JobStatus.PENDING.value, JobStatus.RUNNING.value}:
            raise ConflictError(
                f"Cannot fail job in status '{job.status}'.",
                details={"job_id": job_id, "status": job.status},
            )
        return self._jobs.update_state(
            session,
            job,
            status=JobStatus.FAILED,
            error_details=error_details,
            completed_at=datetime.now(UTC),
        )

    def retry_job(self, session: Session, job_id: str) -> ProcessingJob:
        job = self.get_job(session, job_id)
        if job.status != JobStatus.FAILED.value:
            raise ConflictError(
                f"Only failed jobs can be retried (current status: '{job.status}').",
                details={"job_id": job_id, "status": job.status},
            )
        return self._jobs.update_state(
            session,
            job,
            status=JobStatus.PENDING,
            error_details=None,
            increment_retry=True,
        )

