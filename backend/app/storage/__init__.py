"""Storage provider factory and public exports."""

from __future__ import annotations

from app.core.config import Settings
from app.core.exceptions import ConfigurationError
from app.storage.base import StorageProvider
from app.storage.local import LocalFileStorage


def create_storage_provider(settings: Settings) -> StorageProvider:
    """Instantiate the configured storage backend."""
    if settings.storage_backend == "local":
        return LocalFileStorage(settings.resolved_storage_dir)
    raise ConfigurationError(f"Unsupported storage backend: {settings.storage_backend}")


__all__ = ["LocalFileStorage", "StorageProvider", "create_storage_provider"]

