"""Application service layer for Document metadata management."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.models.document import Document, DocumentStatus
from app.repositories.document_repository import DocumentRepository
from app.storage.base import StorageProvider


class DocumentService:
    """Business logic for querying and managing Document metadata records."""

    def __init__(
        self,
        repository: DocumentRepository | None = None,
        storage: StorageProvider | None = None,
    ) -> None:
        self._repo = repository or DocumentRepository()
        self._storage = storage

    def register_document(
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
    ) -> Document:
        """Create a document metadata record after validating checksum uniqueness and key."""
        normalized_checksum = checksum_sha256.strip().lower()
        existing = self._repo.get_by_checksum(session, normalized_checksum)
        if existing is not None:
            raise ConflictError(
                "A document with this SHA-256 checksum already exists.",
                details={"existing_document_id": existing.id},
            )

        safe_key = (
            self._storage.validate_key(storage_key)
            if self._storage is not None
            else storage_key.strip()
        )

        return self._repo.create(
            session,
            filename=filename.strip(),
            file_type=file_type.strip().lower(),
            size_bytes=size_bytes,
            checksum_sha256=normalized_checksum,
            storage_key=safe_key,
            language=language.strip() or "unknown",
            document_category=document_category.strip() or "unknown",
            page_count=page_count,
            status=DocumentStatus.PENDING,
        )

    def get_document(self, session: Session, document_id: str) -> Document:
        document = self._repo.get_by_id(session, document_id)
        if document is None:
            raise NotFoundError(
                f"Document '{document_id}' was not found.",
                details={"document_id": document_id},
            )
        return document

    def list_documents(
        self,
        session: Session,
        *,
        limit: int = 20,
        offset: int = 0,
        status: DocumentStatus | None = None,
        language: str | None = None,
        document_category: str | None = None,
    ) -> tuple[list[Document], int]:
        return self._repo.list_paginated(
            session,
            limit=limit,
            offset=offset,
            status=status.value if status is not None else None,
            language=language,
            document_category=document_category,
        )

    def transition_status(
        self,
        session: Session,
        document_id: str,
        *,
        status: DocumentStatus,
        error_details: str | None = None,
    ) -> Document:
        document = self.get_document(session, document_id)
        return self._repo.update_status(
            session,
            document,
            status=status,
            error_details=error_details,
        )

