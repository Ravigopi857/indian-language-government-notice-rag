"""Pytest fixtures for BharatDocs AI backend tests."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.logging import shutdown_logging
from app.main import create_app

BACKEND_ROOT = Path(__file__).resolve().parents[1]


def run_alembic_upgrade(database_url: str) -> None:
    """Apply all Alembic migrations to the given database URL."""
    alembic_cfg = Config(str(BACKEND_ROOT / "alembic.ini"))
    alembic_cfg.set_main_option("script_location", str(BACKEND_ROOT / "alembic"))
    alembic_cfg.set_main_option("sqlalchemy.url", database_url)
    command.upgrade(alembic_cfg, "head")


@pytest.fixture
def test_settings(tmp_path: Path) -> Settings:
    """Provide isolated Settings backed by a temporary directory and migrated SQLite DB."""
    db_path = tmp_path / "test.db"
    db_url = f"sqlite:///{db_path.as_posix()}"
    run_alembic_upgrade(db_url)
    return Settings(
        app_env="test",
        debug=False,
        log_level="DEBUG",
        log_format="text",
        log_dir=tmp_path / "logs",
        log_file_enabled=True,
        data_dir=tmp_path / "data",
        upload_dir=tmp_path / "data" / "uploads",
        storage_dir=tmp_path / "data" / "storage",
        database_url=db_url,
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


@pytest.fixture
def db_session(client: TestClient) -> Iterator[Session]:
    """Provide a SQLAlchemy Session bound to the migrated test application database."""
    session_factory = client.app.state.session_factory
    session: Session = session_factory()
    try:
        yield session
    finally:
        session.close()
