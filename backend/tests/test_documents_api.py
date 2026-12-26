"""Tests for Document models, service, repository, and API endpoints."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError
from app.models.document import DocumentStatus
from app.services.document_service import DocumentService
from app.storage import LocalFileStorage


def test_document_service_lifecycle_and_duplicate_checksum(
    db_session: Session,
    client: TestClient,
) -> None:
    storage: LocalFileStorage = client.app.state.storage
    service = DocumentService(storage=storage)
    checksum = "a" * 64

    created = service.register_document(
        db_session,
        filename="guntur-notice.pdf",
        file_type="scanned",
        size_bytes=2661799,
        checksum_sha256=checksum,
        storage_key="2026/guntur-notice.pdf",
        language="Telugu",
        document_category="government_notice",
        page_count=5,
    )
    assert created.status == DocumentStatus.PENDING.value
    assert created.storage_key == "2026/guntur-notice.pdf"

    with pytest.raises(ConflictError):
        service.register_document(
            db_session,
            filename="duplicate.pdf",
            file_type="scanned",
            size_bytes=2661799,
            checksum_sha256=checksum.upper(),
            storage_key="2026/duplicate.pdf",
        )

    updated = service.transition_status(
        db_session,
        created.id,
        status=DocumentStatus.READY,
    )
    assert updated.status == DocumentStatus.READY.value


def test_documents_api_list_filter_pagination_and_detail(
    db_session: Session,
    client: TestClient,
) -> None:
    service = DocumentService()
    doc1 = service.register_document(
        db_session,
        filename="csir-cdri.pdf",
        file_type="digital",
        size_bytes=1356280,
        checksum_sha256="b" * 64,
        storage_key="docs/csir-cdri.pdf",
        language="Hindi",
        document_category="recruitment",
        page_count=70,
    )
    doc2 = service.register_document(
        db_session,
        filename="kslsa.pdf",
        file_type="digital",
        size_bytes=1302894,
        checksum_sha256="c" * 64,
        storage_key="docs/kslsa.pdf",
        language="Kannada",
        document_category="gazette",
        page_count=11,
    )
    service.transition_status(db_session, doc2.id, status=DocumentStatus.READY)

    list_resp = client.get("/api/v1/documents?limit=1&offset=0")
    assert list_resp.status_code == 200
    payload = list_resp.json()
    assert len(payload["items"]) == 1
    assert payload["pagination"] == {"total": 2, "limit": 1, "offset": 0}

    filtered = client.get("/api/v1/documents?language=Kannada&status=ready")
    assert filtered.status_code == 200
    assert filtered.json()["pagination"]["total"] == 1
    assert filtered.json()["items"][0]["id"] == doc2.id

    detail = client.get(f"/api/v1/documents/{doc1.id}")
    assert detail.status_code == 200
    assert detail.json()["filename"] == "csir-cdri.pdf"
    assert detail.json()["checksum_sha256"] == "b" * 64


def test_documents_api_not_found_and_validation_errors(client: TestClient) -> None:
    missing = client.get("/api/v1/documents/non-existent-id")
    assert missing.status_code == 404
    assert missing.json()["error"]["code"] == "NOT_FOUND"

    invalid = client.get("/api/v1/documents?limit=0")
    assert invalid.status_code == 422
    assert invalid.json()["error"]["code"] == "VALIDATION_ERROR"

