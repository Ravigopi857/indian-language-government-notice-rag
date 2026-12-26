"""Local filesystem storage implementation with strict path traversal protection."""

from __future__ import annotations

from pathlib import Path, PurePosixPath, PureWindowsPath

from app.core.exceptions import NotFoundError, ValidationAppError
from app.storage.base import StorageProvider
from app.utils.paths import ensure_directory, is_directory_writable


class LocalFileStorage(StorageProvider):
    """Store and retrieve artifacts safely under a dedicated local root directory."""

    provider_name = "local"

    def __init__(self, root_dir: Path) -> None:
        self._root_dir = ensure_directory(root_dir).resolve()

    @property
    def root_dir(self) -> Path:
        return self._root_dir

    def validate_key(self, storage_key: str) -> str:
        """Normalize and validate a relative storage key against traversal attacks."""
        if not isinstance(storage_key, str):
            raise ValidationAppError("Storage key must be a string.")

        raw = storage_key.strip()
        if not raw or "\x00" in raw:
            raise ValidationAppError("Storage key must be a non-empty safe relative path.")

        if raw.startswith(("/", "\\")):
            raise ValidationAppError("Absolute paths are not permitted in storage keys.")

        if PureWindowsPath(raw).drive or ":" in raw:
            raise ValidationAppError("Drive-qualified paths are not permitted in storage keys.")

        normalized = raw.replace("\\", "/")
        parts = [part for part in normalized.split("/") if part != ""]
        if not parts or any(part in {".", ".."} for part in parts):
            raise ValidationAppError("Path traversal segments are not permitted in storage keys.")

        canonical_posix = PurePosixPath(*parts).as_posix()
        resolved = (self._root_dir / canonical_posix).resolve()
        if resolved == self._root_dir or not resolved.is_relative_to(self._root_dir):
            raise ValidationAppError("Resolved storage path escapes the configured storage root.")

        return canonical_posix

    def resolve_path(self, storage_key: str) -> Path:
        """Return a validated absolute Path inside the storage root."""
        safe_key = self.validate_key(storage_key)
        return (self._root_dir / safe_key).resolve()

    def exists(self, storage_key: str) -> bool:
        return self.resolve_path(storage_key).is_file()

    def save_bytes(self, storage_key: str, content: bytes) -> str:
        safe_key = self.validate_key(storage_key)
        target = (self._root_dir / safe_key).resolve()
        ensure_directory(target.parent)
        target.write_bytes(content)
        return safe_key

    def read_bytes(self, storage_key: str) -> bytes:
        target = self.resolve_path(storage_key)
        if not target.is_file():
            raise NotFoundError(f"Stored artifact not found for key '{storage_key}'.")
        return target.read_bytes()

    def delete(self, storage_key: str) -> bool:
        target = self.resolve_path(storage_key)
        if not target.is_file():
            return False
        target.unlink()
        return True

    def health_check(self) -> tuple[bool, str | None]:
        if is_directory_writable(self._root_dir):
            return True, None
        return False, f"Storage directory is missing or not writable: {self._root_dir}"

