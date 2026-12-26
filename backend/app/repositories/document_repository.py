"""SQLAlchemy repository for Document records."""

from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.document import Document, DocumentStatus


class DocumentRepository:
    """Data-access operations for Document entities."""

    def create(
        self,
        session: Session,
        *,
        filename: str,
        file_type: str,
        size_bytes: int,
        checksum_sha256: str,
        storage_key: str,
        language: str = "unknown",
        document_category: str = "unknown",
        page_count: int | None = None,
        status: DocumentStatus = DocumentStatus.PENDING,
        error_details: str | None = None,
    ) -> Document:
        document = Document(
            filename=filename,
            file_type=file_type,
            size_bytes=size_bytes,
            checksum_sha256=checksum_sha256,
            storage_key=storage_key,
            language=language,
            document_category=document_category,
            page_count=page_count,
            status=status.value,
            error_details=error_details,
        )
        session.add(document)
        session.commit()
        session.refresh(document)
        return document

    def get_by_id(self, session: Session, document_id: str) -> Document | None:
        return session.get(Document, document_id)

    def get_by_checksum(self, session: Session, checksum_sha256: str) -> Document | None:
        stmt = select(Document).where(Document.checksum_sha256 == checksum_sha256)
        return session.execute(stmt).scalar_one_or_none()

    def list_paginated(
        self,
        session: Session,
        *,
        limit: int = 20,
        offset: int = 0,
        status: str | None = None,
        language: str | None = None,
        document_category: str | None = None,
    ) -> tuple[list[Document], int]:
        filters = []
        if status is not None:
            filters.append(Document.status == status)
        if language is not None:
            filters.append(Document.language == language)
        if document_category is not None:
            filters.append(Document.document_category == document_category)

        count_stmt = select(func.count(Document.id)).where(*filters)
        total = int(session.execute(count_stmt).scalar_one())

        items_stmt = (
            select(Document)
            .where(*filters)
            .order_by(Document.created_at.desc(), Document.id.asc())
            .limit(limit)
            .offset(offset)
        )
        items = list(session.execute(items_stmt).scalars().all())
        return items, total

    def update_status(
        self,
        session: Session,
        document: Document,
        *,
        status: DocumentStatus,
        error_details: str | None = None,
    ) -> Document:
        document.status = status.value
        document.error_details = error_details
        session.add(document)
        session.commit()
        session.refresh(document)
        return document

