"""Shared API response, pagination, and error envelope schemas."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class ErrorDetail(BaseModel):
    """Structured error payload inside an error response."""

    code: str
    message: str
    details: dict[str, Any] | None = None


class ErrorResponse(BaseModel):
    """Standardized error envelope returned for all handled API failures."""

    error: ErrorDetail
    request_id: str


class PaginationMeta(BaseModel):
    """Pagination metadata returned alongside list responses."""

    total: int = Field(ge=0)
    limit: int = Field(ge=1)
    offset: int = Field(ge=0)
