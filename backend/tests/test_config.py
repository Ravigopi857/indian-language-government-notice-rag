"""Tests for centralized configuration loading and validation."""

from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import ValidationError

from app.core.config import REPO_ROOT, Settings, get_settings


def test_settings_defaults() -> None:
    settings = Settings(_env_file=None)
    assert settings.app_name == "BharatDocs AI"
    assert settings.app_env == "development"
    assert settings.api_v1_prefix == "/api/v1"
    assert settings.log_level == "INFO"
    assert settings.log_format == "text"
    assert settings.max_upload_size_mb == 25


def test_cors_origins_parses_comma_separated_and_json_strings() -> None:
    csv_settings = Settings(
        _env_file=None,
        cors_origins="http://localhost:5173, http://127.0.0.1:5173 ",
    )
    assert csv_settings.cors_origins == [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

    json_settings = Settings(
        _env_file=None,
        cors_origins='["https://app.example.in", "http://localhost:3000"]',
    )
    assert json_settings.cors_origins == [
        "https://app.example.in",
        "http://localhost:3000",
    ]


def test_api_prefix_and_log_settings_normalization() -> None:
    settings = Settings(
        _env_file=None,
        api_v1_prefix="api/v1/",
        log_level="debug",
        log_format="JSON",
    )
    assert settings.api_v1_prefix == "/api/v1"
    assert settings.log_level == "DEBUG"
    assert settings.log_format == "json"


def test_invalid_port_and_log_level_raise_validation_error() -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None, api_port=70000)

    with pytest.raises(ValidationError):
        Settings(_env_file=None, log_level="TRACE")


def test_relative_paths_resolve_against_repo_root(tmp_path: Path) -> None:
    settings = Settings(_env_file=None, data_dir=Path("data"))
    assert settings.resolved_data_dir == (REPO_ROOT / "data").resolve()

    abs_settings = Settings(_env_file=None, data_dir=tmp_path / "custom")
    assert abs_settings.resolved_data_dir == tmp_path / "custom"


def test_get_settings_returns_cached_instance() -> None:
    get_settings.cache_clear()
    first = get_settings()
    second = get_settings()
    assert first is second

