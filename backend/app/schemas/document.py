"""Pydantic schemas for Document API responses."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.document import DocumentStatus
from app.schemas.common import PaginationMeta


class DocumentRead(BaseModel):
    """Public representation of a persisted Document record."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    filename: str
    file_type: str
    size_bytes: int
    checksum_sha256: str
    language: str
    document_category: str
    page_count: int | None
    storage_key: str
    status: DocumentStatus
    error_details: str | None
    created_at: datetime
    updated_at: datetime


class DocumentListResponse(BaseModel):
    """Paginated Document list response."""

    items: list[DocumentRead]
    pagination: PaginationMeta

