"""Tests for ProcessingJob models, service state transitions, and API endpoints."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.models.processing_job import JobStatus, JobTaskType
from app.services.document_service import DocumentService
from app.services.processing_job_service import ProcessingJobService


def test_processing_job_service_transitions_and_retries(
    db_session: Session,
) -> None:
    doc_service = DocumentService()
    job_service = ProcessingJobService()

    with pytest.raises(NotFoundError):
        job_service.create_job(
            db_session,
            document_id="missing-doc",
            task_type=JobTaskType.OCR,
        )

    doc = doc_service.register_document(
        db_session,
        filename="medak-notice.pdf",
        file_type="digital",
        size_bytes=701581,
        checksum_sha256="d" * 64,
        storage_key="docs/medak-notice.pdf",
        language="Telugu",
        document_category="government_notice",
        page_count=1,
    )

    job = job_service.create_job(db_session, document_id=doc.id, task_type=JobTaskType.OCR)
    assert job.status == JobStatus.PENDING.value
    assert job.retry_count == 0

    job = job_service.start_job(db_session, job.id)
    assert job.status == JobStatus.RUNNING.value
    assert job.started_at is not None

    job = job_service.fail_job(db_session, job.id, error_details="OCR binary unavailable")
    assert job.status == JobStatus.FAILED.value
    assert job.error_details == "OCR binary unavailable"
    assert job.completed_at is not None

    job = job_service.retry_job(db_session, job.id)
    assert job.status == JobStatus.PENDING.value
    assert job.retry_count == 1
    assert job.error_details is None

    job = job_service.start_job(db_session, job.id)
    job = job_service.complete_job(db_session, job.id)
    assert job.status == JobStatus.COMPLETED.value

    with pytest.raises(ConflictError):
        job_service.retry_job(db_session, job.id)


def test_jobs_api_list_filter_and_detail(
    db_session: Session,
    client: TestClient,
) -> None:
    doc_service = DocumentService()
    job_service = ProcessingJobService()

    doc = doc_service.register_document(
        db_session,
        filename="crri.pdf",
        file_type="hybrid",
        size_bytes=3014858,
        checksum_sha256="e" * 64,
        storage_key="docs/crri.pdf",
        language="Hindi",
        document_category="recruitment",
        page_count=36,
    )
    job1 = job_service.create_job(
        db_session,
        document_id=doc.id,
        task_type=JobTaskType.TEXT_EXTRACTION,
    )
    job2 = job_service.create_job(
        db_session,
        document_id=doc.id,
        task_type=JobTaskType.TABLE_EXTRACTION,
    )
    job_service.start_job(db_session, job2.id)

    resp = client.get(f"/api/v1/jobs?document_id={doc.id}&status=running")
    assert resp.status_code == 200
    body = resp.json()
    assert body["pagination"]["total"] == 1
    assert body["items"][0]["id"] == job2.id
    assert body["items"][0]["task_type"] == "table_extraction"

    detail = client.get(f"/api/v1/jobs/{job1.id}")
    assert detail.status_code == 200
    assert detail.json()["status"] == "pending"

    missing = client.get("/api/v1/jobs/non-existent-job")
    assert missing.status_code == 404
    assert missing.json()["error"]["code"] == "NOT_FOUND"

    invalid = client.get("/api/v1/jobs?status=not_a_real_status")
    assert invalid.status_code == 422
    assert invalid.json()["error"]["code"] == "VALIDATION_ERROR"

