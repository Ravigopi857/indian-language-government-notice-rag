"""Abstract storage provider interface for future backend pluggability."""

from __future__ import annotations

from abc import ABC, abstractmethod


class StorageProvider(ABC):
    """Minimal contract for document artifact storage backends."""

    provider_name: str

    @abstractmethod
    def validate_key(self, storage_key: str) -> str:
        """Validate and normalize a relative storage key, rejecting unsafe paths."""

    @abstractmethod
    def exists(self, storage_key: str) -> bool:
        """Return True if the artifact exists in storage."""

    @abstractmethod
    def save_bytes(self, storage_key: str, content: bytes) -> str:
        """Persist raw bytes under storage_key and return the canonical key."""

    @abstractmethod
    def read_bytes(self, storage_key: str) -> bytes:
        """Read raw bytes stored at storage_key."""

    @abstractmethod
    def delete(self, storage_key: str) -> bool:
        """Remove an artifact if present; return True when deleted."""

    @abstractmethod
    def health_check(self) -> tuple[bool, str | None]:
        """Verify storage backend accessibility."""

