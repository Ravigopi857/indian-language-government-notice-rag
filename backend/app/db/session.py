"""Database engine, session factory, and connectivity verification."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

from fastapi import Request
from sqlalchemy import Engine, create_engine, event, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker

from app.core.exceptions import ServiceUnavailableError


def create_db_engine(database_url: str, *, echo: bool = False) -> Engine:
    """Create a SQLAlchemy Engine compatible with SQLite and PostgreSQL URLs."""
    url = make_url(database_url)
    backend_name = url.get_backend_name()
    engine_kwargs: dict[str, Any] = {"echo": echo, "future": True}

    is_sqlite = backend_name == "sqlite"
    is_memory_sqlite = is_sqlite and (
        not url.database
        or url.database == ":memory:"
        or url.database.startswith("file::memory:")
    )

    if is_sqlite:
        if not is_memory_sqlite and url.database:
            Path(url.database).parent.mkdir(parents=True, exist_ok=True)
        engine_kwargs["connect_args"] = {"check_same_thread": False}
    else:
        engine_kwargs["pool_pre_ping"] = True

    engine = create_engine(database_url, **engine_kwargs)

    if is_sqlite:

        @event.listens_for(engine, "connect")
        def _configure_sqlite_connection(dbapi_connection: Any, _: Any) -> None:
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            if not is_memory_sqlite:
                cursor.execute("PRAGMA journal_mode=WAL")
            cursor.close()

    return engine


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    """Create a configured SQLAlchemy session factory."""
    return sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False,
    )


def check_database_connectivity(engine: Engine) -> tuple[bool, str | None]:
    """Verify live database connectivity using a lightweight SELECT 1 probe."""
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return True, None
    except SQLAlchemyError as exc:
        return False, f"Database check failed: {type(exc).__name__}"


def get_db_session(request: Request) -> Iterator[Session]:
    """FastAPI dependency yielding a scoped SQLAlchemy Session."""
    session_factory = getattr(request.app.state, "session_factory", None)
    if session_factory is None:
        raise ServiceUnavailableError("Database session factory is not initialized.")

    session: Session = session_factory()
    try:
        yield session
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()

