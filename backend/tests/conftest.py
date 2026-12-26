"""Pytest fixtures for BharatDocs AI backend tests."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.core.logging import shutdown_logging
from app.main import create_app


@pytest.fixture
def test_settings(tmp_path: Path) -> Settings:
    """Provide isolated Settings backed by a temporary directory."""
    return Settings(
        app_env="test",
        debug=False,
        log_level="DEBUG",
        log_format="text",
        log_dir=tmp_path / "logs",
        log_file_enabled=True,
        data_dir=tmp_path / "data",
        upload_dir=tmp_path / "data" / "uploads",
    )


@pytest.fixture
def test_app(test_settings: Settings) -> FastAPI:
    """Create a FastAPI app configured with isolated test settings."""
    return create_app(test_settings)


@pytest.fixture
def client(test_app: FastAPI) -> Iterator[TestClient]:
    """Provide a TestClient that triggers lifespan startup and shutdown."""
    with TestClient(test_app, raise_server_exceptions=False) as test_client:
        yield test_client
    shutdown_logging()

