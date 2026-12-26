"""Tests for database configuration, connectivity, and Alembic migrations."""

from __future__ import annotations

from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import inspect

from app.core.config import REPO_ROOT, Settings
from app.db.session import check_database_connectivity, create_db_engine

BACKEND_ROOT = Path(__file__).resolve().parents[1]


def test_database_url_resolution_for_sqlite_and_postgresql() -> None:
    rel_settings = Settings(_env_file=None, database_url="sqlite:///./data/local.db")
    expected_path = (REPO_ROOT / "data" / "local.db").resolve()
    assert rel_settings.sqlite_db_path == expected_path
    assert rel_settings.resolved_database_url == f"sqlite:///{expected_path.as_posix()}"

    mem_settings = Settings(_env_file=None, database_url="sqlite:///:memory:")
    assert mem_settings.sqlite_db_path is None
    assert mem_settings.resolved_database_url == "sqlite:///:memory:"

    pg_url = "postgresql+psycopg://user:pass@localhost:5432/bharatdocs"
    pg_settings = Settings(_env_file=None, database_url=pg_url)
    assert pg_settings.sqlite_db_path is None
    assert pg_settings.resolved_database_url == pg_url


def test_alembic_upgrade_and_downgrade_cycle(tmp_path: Path) -> None:
    db_path = tmp_path / "alembic_test.db"
    db_url = f"sqlite:///{db_path.as_posix()}"

    alembic_cfg = Config(str(BACKEND_ROOT / "alembic.ini"))
    alembic_cfg.set_main_option("script_location", str(BACKEND_ROOT / "alembic"))
    alembic_cfg.set_main_option("sqlalchemy.url", db_url)

    command.upgrade(alembic_cfg, "head")
    engine = create_db_engine(db_url)
    try:
        ok, detail = check_database_connectivity(engine)
        assert ok is True
        assert detail is None
        tables = set(inspect(engine).get_table_names())
        assert {"documents", "processing_jobs", "alembic_version"}.issubset(tables)
    finally:
        engine.dispose()

    command.downgrade(alembic_cfg, "base")
    engine = create_db_engine(db_url)
    try:
        tables = set(inspect(engine).get_table_names())
        assert "documents" not in tables
        assert "processing_jobs" not in tables
    finally:
        engine.dispose()


def test_database_connectivity_check_reports_error_on_unreachable_db(tmp_path: Path) -> None:
    missing_parent = tmp_path / "does_not_exist" / "db.sqlite"
    # Create engine pointing at a directory path (cannot open as sqlite DB file)
    bad_dir = tmp_path / "not_a_file"
    bad_dir.mkdir()
    engine = create_db_engine("sqlite:///:memory:")
    engine.dispose()

    dir_engine = create_db_engine(f"sqlite:///{bad_dir.as_posix()}")
    try:
        ok, detail = check_database_connectivity(dir_engine)
        assert ok is False
        assert detail is not None
        assert "Database check failed" in detail
        assert missing_parent.name == "db.sqlite"
    finally:
        dir_engine.dispose()

