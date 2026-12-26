"""FastAPI application factory and ASGI entrypoint."""

from __future__ import annotations

import time
import uuid
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_v1_router
from app.core.config import Settings, get_settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import configure_logging, get_logger, request_id_ctx, shutdown_logging
from app.db.session import create_db_engine, create_session_factory
from app.storage import create_storage_provider
from app.utils.paths import initialize_runtime_directories

logger = get_logger("main")


def _extract_request_id(request: Request) -> str:
    header_id = request.headers.get("X-Request-ID", "").strip()
    if header_id and len(header_id) <= 64 and header_id.isascii():
        return header_id
    return uuid.uuid4().hex


@asynccontextmanager
async def _lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings: Settings = app.state.settings
    configure_logging(settings)
    initialize_runtime_directories(
        data_dir=settings.resolved_data_dir,
        upload_dir=settings.resolved_upload_dir,
        storage_dir=settings.resolved_storage_dir,
        log_dir=settings.resolved_log_dir if settings.log_file_enabled else None,
    )
    app.state.storage = create_storage_provider(settings)
    db_engine = create_db_engine(
        settings.resolved_database_url,
        echo=settings.database_echo,
    )
    app.state.db_engine = db_engine
    app.state.session_factory = create_session_factory(db_engine)
    logger.info(
        "Starting %s v%s (env=%s)",
        settings.app_name,
        settings.app_version,
        settings.app_env,
    )
    try:
        yield
    finally:
        logger.info("Shutting down %s", settings.app_name)
        db_engine.dispose()
        shutdown_logging()


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create and configure the FastAPI application instance."""
    resolved_settings = settings or get_settings()

    # Keep FastAPI debug=False so Starlette delegates unhandled exceptions to our
    # centralized JSON handler; settings.debug still controls safe error metadata.
    application = FastAPI(
        title=resolved_settings.app_name,
        version=resolved_settings.app_version,
        debug=False,
        lifespan=_lifespan,
    )
    application.state.settings = resolved_settings

    application.add_middleware(
        CORSMiddleware,
        allow_origins=resolved_settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["*"],
        expose_headers=["X-Request-ID"],
    )

    @application.middleware("http")
    async def request_context_middleware(
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        req_id = _extract_request_id(request)
        token = request_id_ctx.set(req_id)
        started = time.perf_counter()
        try:
            response = await call_next(request)
            duration_ms = (time.perf_counter() - started) * 1000.0
            response.headers["X-Request-ID"] = req_id
            logger.info(
                "%s %s -> %d (%.2fms)",
                request.method,
                request.url.path,
                response.status_code,
                duration_ms,
            )
            return response
        finally:
            request_id_ctx.reset(token)

    register_exception_handlers(application)
    application.include_router(api_v1_router, prefix=resolved_settings.api_v1_prefix)

    @application.get("/", tags=["root"], summary="Service root metadata")
    async def root_info() -> dict[str, str]:
        return {
            "service": resolved_settings.app_name,
            "version": resolved_settings.app_version,
            "environment": resolved_settings.app_env,
            "health_url": f"{resolved_settings.api_v1_prefix}/health",
        }

    return application


app = create_app()
