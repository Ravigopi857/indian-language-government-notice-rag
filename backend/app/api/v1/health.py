"""Health and readiness endpoints."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from fastapi import APIRouter, Request, status
from fastapi.responses import JSONResponse

from app.core.config import Settings, get_settings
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
    """Verify local runtime directories required for service operation."""
    settings = _get_app_settings(request)
    checks = [
        _check_directory("data_dir", settings.resolved_data_dir),
        _check_directory("upload_dir", settings.resolved_upload_dir),
    ]
    if settings.log_file_enabled:
        checks.append(_check_directory("log_dir", settings.resolved_log_dir))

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

