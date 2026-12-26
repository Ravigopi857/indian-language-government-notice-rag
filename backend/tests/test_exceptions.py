"""Tests for centralized exception classes and FastAPI error handlers."""

from __future__ import annotations

from pathlib import Path

from fastapi import Query
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.core.exceptions import NotFoundError, ValidationAppError
from app.core.logging import shutdown_logging
from app.main import create_app


def _build_client_with_test_routes(tmp_path: Path, *, debug: bool = False) -> TestClient:
    settings = Settings(
        app_env="test",
        debug=debug,
        log_file_enabled=False,
        data_dir=tmp_path / "data",
        upload_dir=tmp_path / "data" / "uploads",
    )
    app = create_app(settings)

    @app.get("/_test/not-found")
    async def trigger_not_found() -> None:
        raise NotFoundError("Document record not found.", details={"doc_id": "doc-404"})

    @app.get("/_test/validation-app")
    async def trigger_validation_app() -> None:
        raise ValidationAppError("Unsupported document extension.")

    @app.get("/_test/query-validation")
    async def trigger_query_validation(limit: int = Query(..., ge=1, le=50)) -> dict[str, int]:
        return {"limit": limit}

    @app.get("/_test/unhandled")
    async def trigger_unhandled() -> None:
        raise RuntimeError("Simulated internal failure")

    return TestClient(app, raise_server_exceptions=False)


def test_app_error_returns_structured_envelope(tmp_path: Path) -> None:
    with _build_client_with_test_routes(tmp_path) as client:
        response = client.get("/_test/not-found", headers={"X-Request-ID": "req-abc-123"})

    shutdown_logging()
    assert response.status_code == 404
    assert response.headers["X-Request-ID"] == "req-abc-123"
    body = response.json()
    assert body == {
        "error": {
            "code": "NOT_FOUND",
            "message": "Document record not found.",
            "details": {"doc_id": "doc-404"},
        },
        "request_id": "req-abc-123",
    }


def test_request_validation_error_returns_422_envelope(tmp_path: Path) -> None:
    with _build_client_with_test_routes(tmp_path) as client:
        response = client.get("/_test/query-validation?limit=0")

    shutdown_logging()
    assert response.status_code == 422
    body = response.json()
    assert body["error"]["code"] == "VALIDATION_ERROR"
    assert len(body["error"]["details"]["errors"]) == 1
    assert body["request_id"]


def test_http_404_returns_standardized_error(tmp_path: Path) -> None:
    with _build_client_with_test_routes(tmp_path) as client:
        response = client.get("/api/v1/does-not-exist")

    shutdown_logging()
    assert response.status_code == 404
    body = response.json()
    assert body["error"]["code"] == "HTTP_404"
    assert body["request_id"]


def test_unhandled_exception_hides_details_when_not_debug(tmp_path: Path) -> None:
    with _build_client_with_test_routes(tmp_path, debug=False) as client:
        response = client.get("/_test/unhandled")

    shutdown_logging()
    assert response.status_code == 500
    body = response.json()
    assert body["error"]["code"] == "INTERNAL_SERVER_ERROR"
    assert body["error"]["details"] is None


def test_unhandled_exception_exposes_type_only_in_debug(tmp_path: Path) -> None:
    with _build_client_with_test_routes(tmp_path, debug=True) as client:
        response = client.get("/_test/unhandled")

    shutdown_logging()
    assert response.status_code == 500
    body = response.json()
    assert body["error"]["code"] == "INTERNAL_SERVER_ERROR"
    assert body["error"]["details"] == {"exception_type": "RuntimeError"}

