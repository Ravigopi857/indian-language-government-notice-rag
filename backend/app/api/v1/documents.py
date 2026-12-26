"""Document listing and retrieval API endpoints."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db_session
from app.models.document import DocumentStatus
from app.schemas.common import PaginationMeta
from app.schemas.document import DocumentListResponse, DocumentRead
from app.services.document_service import DocumentService

router = APIRouter(prefix="/documents", tags=["documents"])


def _get_document_service() -> DocumentService:
    return DocumentService()


@router.get(
    "",
    response_model=DocumentListResponse,
    summary="List registered documents",
)
def list_documents(
    session: Annotated[Session, Depends(get_db_session)],
    service: Annotated[DocumentService, Depends(_get_document_service)],
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
    status: Annotated[DocumentStatus | None, Query()] = None,
    language: Annotated[str | None, Query(min_length=1, max_length=64)] = None,
    document_category: Annotated[str | None, Query(min_length=1, max_length=128)] = None,
) -> DocumentListResponse:
    """Return a paginated list of document metadata records."""
    items, total = service.list_documents(
        session,
        limit=limit,
        offset=offset,
        status=status,
        language=language,
        document_category=document_category,
    )
    return DocumentListResponse(
        items=[DocumentRead.model_validate(item) for item in items],
        pagination=PaginationMeta(total=total, limit=limit, offset=offset),
    )


@router.get(
    "/{document_id}",
    response_model=DocumentRead,
    summary="Get document details by ID",
)
def get_document(
    document_id: str,
    session: Annotated[Session, Depends(get_db_session)],
    service: Annotated[DocumentService, Depends(_get_document_service)],
) -> DocumentRead:
    """Retrieve metadata for a single document."""
    document = service.get_document(session, document_id)
    return DocumentRead.model_validate(document)

