"""Cross-platform filesystem path utilities."""

from __future__ import annotations

import os
from pathlib import Path


def ensure_directory(path: Path) -> Path:
    """Create a directory if missing and ensure it is not a file."""
    path.mkdir(parents=True, exist_ok=True)
    if not path.is_dir():
        raise NotADirectoryError(f"Expected directory at {path}")
    return path


def is_directory_writable(path: Path) -> bool:
    """Verify a directory exists and is accessible for read/write operations."""
    if not path.exists() or not path.is_dir():
        return False
    return os.access(path, os.R_OK | os.W_OK)


def initialize_runtime_directories(
    *,
    data_dir: Path,
    upload_dir: Path,
    storage_dir: Path | None = None,
    log_dir: Path | None = None,
) -> dict[str, Path]:
    """Initialize required local runtime directories at application startup."""
    initialized: dict[str, Path] = {
        "data_dir": ensure_directory(data_dir),
        "upload_dir": ensure_directory(upload_dir),
    }
    if storage_dir is not None:
        initialized["storage_dir"] = ensure_directory(storage_dir)
    if log_dir is not None:
        initialized["log_dir"] = ensure_directory(log_dir)
    return initialized

