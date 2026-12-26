"""Tests for storage abstraction and path traversal protection."""

from __future__ import annotations

from pathlib import Path

import pytest

from app.core.config import Settings
from app.core.exceptions import NotFoundError, ValidationAppError
from app.storage import LocalFileStorage, create_storage_provider


def test_local_storage_round_trip_and_health(tmp_path: Path) -> None:
    storage = LocalFileStorage(tmp_path / "storage")
    ok, detail = storage.health_check()
    assert ok is True
    assert detail is None

    saved_key = storage.save_bytes("telugu\\notices/sample.txt", b"BharatDocs artifact")
    assert saved_key == "telugu/notices/sample.txt"
    assert storage.exists(saved_key) is True
    assert storage.read_bytes(saved_key) == b"BharatDocs artifact"
    assert storage.delete(saved_key) is True
    assert storage.delete(saved_key) is False

    with pytest.raises(NotFoundError):
        storage.read_bytes(saved_key)


@pytest.mark.parametrize(
    "unsafe_key",
    [
        "",
        "   ",
        "../outside.pdf",
        "nested/../../outside.pdf",
        "./relative.pdf",
        "/etc/passwd",
        "\\Windows\\System32\\drivers\\etc\\hosts",
        "C:\\temp\\secret.pdf",
        "D:relative.pdf",
        "bad\x00key.pdf",
    ],
)
def test_local_storage_rejects_unsafe_paths(tmp_path: Path, unsafe_key: str) -> None:
    storage = LocalFileStorage(tmp_path / "storage")
    with pytest.raises(ValidationAppError):
        storage.validate_key(unsafe_key)


def test_create_storage_provider_from_settings(tmp_path: Path) -> None:
    settings = Settings(_env_file=None, storage_backend="local", storage_dir=tmp_path / "store")
    provider = create_storage_provider(settings)
    assert isinstance(provider, LocalFileStorage)
    assert provider.provider_name == "local"
    assert provider.root_dir == (tmp_path / "store").resolve()

