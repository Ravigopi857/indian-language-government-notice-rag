"""Tests for liveness, readiness, and root metadata endpoints."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from app.core.config import Settings
from app.core.logging import shutdown_logging
from app.main import create_app


def test_root_endpoint_returns_service_metadata(client: TestClient) -> None:
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["service"] == "BharatDocs AI"
    assert data["environment"] == "test"
    assert data["health_url"] == "/api/v1/health"


def test_health_endpoint_returns_ok_and_request_id(client: TestClient) -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert "X-Request-ID" in response.headers
    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "BharatDocs AI"
    assert data["version"] == "0.1.0"
    assert data["environment"] == "test"
    assert "timestamp" in data


def test_readiness_endpoint_succeeds_when_subsystems_ready(client: TestClient) -> None:
    response = client.get("/api/v1/health/ready")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ready"
    check_names = {check["name"] for check in data["checks"]}
    assert check_names == {"data_dir", "upload_dir", "storage_dir", "log_dir", "database"}
    assert all(check["status"] == "ok" for check in data["checks"])


def test_readiness_endpoint_returns_503_when_directory_missing(tmp_path: Path) -> None:
    missing_upload_dir = tmp_path / "data" / "uploads"
    settings = Settings(
        app_env="test",
        log_file_enabled=False,
        data_dir=tmp_path / "data",
        upload_dir=missing_upload_dir,
        storage_dir=tmp_path / "data" / "storage",
        database_url=f"sqlite:///{(tmp_path / 'ready.db').as_posix()}",
    )
    app = create_app(settings)
    with TestClient(app) as test_client:
        missing_upload_dir.rmdir()
        response = test_client.get("/api/v1/health/ready")

    shutdown_logging()
    assert response.status_code == 503
    data = response.json()
    assert data["status"] == "not_ready"
    upload_check = next(item for item in data["checks"] if item["name"] == "upload_dir")
    assert upload_check["status"] == "error"


def test_readiness_endpoint_returns_503_when_database_unavailable(client: TestClient) -> None:
    original_engine = client.app.state.db_engine
    client.app.state.db_engine = None
    try:
        response = client.get("/api/v1/health/ready")
    finally:
        client.app.state.db_engine = original_engine

    assert response.status_code == 503
    data = response.json()
    assert data["status"] == "not_ready"
    db_check = next(item for item in data["checks"] if item["name"] == "database")
    assert db_check["status"] == "error"
