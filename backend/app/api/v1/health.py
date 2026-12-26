"""Health and readiness endpoints."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from fastapi import APIRouter, Request, status
from fastapi.responses import JSONResponse

from app.core.config import Settings, get_settings
from app.db.session import check_database_connectivity
from app.schemas.health import HealthResponse, ReadinessCheck, ReadinessResponse
from app.utils.paths import is_directory_writable

router = APIRouter(tags=["health"])


def _get_app_settings(request: Request) -> Settings:
    settings = getattr(request.app.state, "settings", None)
    return settings if isinstance(settings, Settings) else get_settings()


def _check_directory(name: str, path: Path) -> ReadinessCheck:
    if is_directory_writable(path):
        return ReadinessCheck(name=name, status="ok")
    return ReadinessCheck(
        name=name,
        status="error",
        detail=f"Directory is missing or not writable: {path}",
    )


def _check_database(request: Request) -> ReadinessCheck:
    engine = getattr(request.app.state, "db_engine", None)
    if engine is None:
        return ReadinessCheck(
            name="database",
            status="error",
            detail="Database engine is not initialized.",
        )
    ok, detail = check_database_connectivity(engine)
    return ReadinessCheck(name="database", status="ok" if ok else "error", detail=detail)


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Service liveness check",
)
async def get_health(request: Request) -> HealthResponse:
    """Return lightweight service liveness metadata."""
    settings = _get_app_settings(request)
    return HealthResponse(
        status="ok",
        service=settings.app_name,
        version=settings.app_version,
        environment=settings.app_env,
        timestamp=datetime.now(UTC),
    )


@router.get(
    "/health/ready",
    response_model=ReadinessResponse,
    summary="Service readiness check",
)
async def get_readiness(request: Request) -> ReadinessResponse | JSONResponse:
    """Verify local runtime directories, storage, and database connectivity."""
    settings = _get_app_settings(request)
    checks = [
        _check_directory("data_dir", settings.resolved_data_dir),
        _check_directory("upload_dir", settings.resolved_upload_dir),
        _check_directory("storage_dir", settings.resolved_storage_dir),
    ]
    if settings.log_file_enabled:
        checks.append(_check_directory("log_dir", settings.resolved_log_dir))
    checks.append(_check_database(request))

    all_ok = all(check.status == "ok" for check in checks)
    payload = ReadinessResponse(
        status="ready" if all_ok else "not_ready",
        service=settings.app_name,
        version=settings.app_version,
        environment=settings.app_env,
        timestamp=datetime.now(UTC),
        checks=checks,
    )
    if not all_ok:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content=payload.model_dump(mode="json"),
        )
    return payload
