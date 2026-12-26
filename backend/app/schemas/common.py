"""Shared API response and error envelope schemas."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel


class ErrorDetail(BaseModel):
    """Structured error payload inside an error response."""

    code: str
    message: str
    details: dict[str, Any] | None = None


class ErrorResponse(BaseModel):
    """Standardized error envelope returned for all handled API failures."""

    error: ErrorDetail
    request_id: str

