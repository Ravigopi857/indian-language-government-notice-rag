"""Tests for structured logging configuration and request-ID propagation."""

from __future__ import annotations

import json
import logging
from pathlib import Path

from app.core.config import Settings
from app.core.logging import (
    LOG_FILE_NAME,
    configure_logging,
    get_logger,
    request_id_ctx,
    shutdown_logging,
)


def test_json_logging_writes_structured_file_with_request_id(tmp_path: Path) -> None:
    settings = Settings(
        _env_file=None,
        log_level="INFO",
        log_format="json",
        log_dir=tmp_path / "logs",
        log_file_enabled=True,
    )
    configure_logging(settings)
    logger = get_logger("test_module")

    token = request_id_ctx.set("req-json-001")
    try:
        logger.info("Document pipeline initialized")
    finally:
        request_id_ctx.reset(token)
        shutdown_logging()

    log_file = tmp_path / "logs" / LOG_FILE_NAME
    assert log_file.exists()
    content = log_file.read_text(encoding="utf-8").strip().splitlines()
    assert len(content) == 1
    parsed = json.loads(content[0])
    assert parsed["level"] == "INFO"
    assert parsed["logger"] == "bharatdocs.test_module"
    assert parsed["request_id"] == "req-json-001"
    assert parsed["message"] == "Document pipeline initialized"


def test_reconfiguring_logging_does_not_duplicate_handlers(tmp_path: Path) -> None:
    settings = Settings(
        _env_file=None,
        log_format="text",
        log_dir=tmp_path / "logs",
        log_file_enabled=False,
    )
    root_app_logger = configure_logging(settings)
    configure_logging(settings)
    assert len(root_app_logger.handlers) == 1
    assert isinstance(root_app_logger.handlers[0], logging.StreamHandler)
    shutdown_logging()

