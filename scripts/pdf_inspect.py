"""Lightweight, read-only PDF inspection and dataset manifest utilities (stdlib-only)."""

from __future__ import annotations

import hashlib
import re
import zlib
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

CHUNK_SIZE = 65536
PDF_HEADER_RE = re.compile(rb"%PDF-(\d+\.\d+)")
OBJSTM_RE = re.compile(
    rb"<<(.*?/Type\s*/ObjStm\b.*?)>>\s*stream\r?\n(.*?)\r?\nendstream",
    re.DOTALL,
)
STREAM_RE = re.compile(rb"stream\r?\n(.*?)\r?\nendstream", re.DOTALL)
INFO_FIELD_RE = re.compile(
    rb"/(Title|Author|Subject|Creator|Producer|CreationDate|ModDate)\s*\(([^)]{0,200})\)"
)
PAGES_COUNT_RE = re.compile(rb"/Type\s*/Pages\b[^>]*?/Count\s+(\d+)")
PAGE_OBJ_RE = re.compile(rb"/Type\s*/Page\b(?!s)")
FONT_OBJ_RE = re.compile(rb"/Type\s*/Font\b")
IMAGE_OBJ_RE = re.compile(rb"/Subtype\s*/Image\b")
TEXT_OP_RE = re.compile(rb"\bBT\b.*?\bET\b", re.DOTALL)


@dataclass
class PdfInspectionResult:
    """Structural and metadata facts extracted read-only from a PDF file."""

    document_id: str
    filename: str
    relative_path: str
    sha256: str
    size_bytes: int
    pdf_version: str | None
    page_count: int | None
    encrypted: bool
    has_eof: bool
    metadata: dict[str, str]
    font_object_count: int
    image_object_count: int
    has_extractable_text_operators: bool
    is_duplicate_of: str | None
    validation_status: str
    validation_issues: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def compute_sha256(path: Path) -> str:
    """Compute SHA-256 digest using bounded memory chunks."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(CHUNK_SIZE):
            digest.update(chunk)
    return digest.hexdigest()


def discover_pdfs(source_dir: Path) -> list[Path]:
    """Recursively discover PDF files in deterministic sorted order."""
    if not source_dir.exists() or not source_dir.is_dir():
        raise FileNotFoundError(f"Source directory not found: {source_dir}")
    pdfs = [
        item
        for item in source_dir.rglob("*")
        if item.is_file() and item.suffix.lower() == ".pdf"
    ]
    return sorted(pdfs, key=lambda p: p.relative_to(source_dir).as_posix().lower())


def _decompress_objstms(raw: bytes) -> bytes:
    """Decompress PDF 1.5+ object streams for accurate metadata and object counts."""
    chunks: list[bytes] = []
    for _, stream_body in OBJSTM_RE.findall(raw):
        try:
            chunks.append(zlib.decompress(stream_body))
        except zlib.error:
            continue
    return b"\n".join(chunks)


def _detect_text_operators(raw: bytes) -> bool:
    """Check raw and Flate-compressed streams for PDF text object operators."""
    if TEXT_OP_RE.search(raw):
        return True
    for stream_body in STREAM_RE.findall(raw):
        try:
            unpacked = zlib.decompress(stream_body)
        except zlib.error:
            continue
        if TEXT_OP_RE.search(unpacked):
            return True
    return False


def _decode_pdf_text(raw_value: bytes) -> str:
    if raw_value.startswith((b"\xfe\xff", b"\xff\xfe")):
        return raw_value.decode("utf-16", errors="replace").strip("\x00 ")
    return raw_value.decode("latin-1", errors="replace").strip()


def inspect_pdf_file(
    pdf_path: Path,
    source_dir: Path,
    *,
    document_id: str,
    seen_hashes: dict[str, str] | None = None,
) -> PdfInspectionResult:
    """Inspect a single PDF file without modifying or copying it."""
    rel_path = pdf_path.relative_to(source_dir).as_posix()
    size_bytes = pdf_path.stat().st_size
    issues: list[str] = []

    if size_bytes == 0:
        return PdfInspectionResult(
            document_id=document_id,
            filename=pdf_path.name,
            relative_path=rel_path,
            sha256=compute_sha256(pdf_path),
            size_bytes=0,
            pdf_version=None,
            page_count=0,
            encrypted=False,
            has_eof=False,
            metadata={},
            font_object_count=0,
            image_object_count=0,
            has_extractable_text_operators=False,
            is_duplicate_of=None,
            validation_status="invalid_empty",
            validation_issues=["File is 0 bytes (empty)."],
        )

    sha256 = compute_sha256(pdf_path)
    duplicate_of: str | None = None
    if seen_hashes is not None:
        if sha256 in seen_hashes:
            duplicate_of = seen_hashes[sha256]
            issues.append(f"Duplicate SHA-256 checksum matching {duplicate_of}.")
        else:
            seen_hashes[sha256] = rel_path

    raw = pdf_path.read_bytes()
    header_match = PDF_HEADER_RE.match(raw[:32])
    if not header_match:
        issues.append("Missing valid %PDF- header; file may be corrupted or not a PDF.")
        return PdfInspectionResult(
            document_id=document_id,
            filename=pdf_path.name,
            relative_path=rel_path,
            sha256=sha256,
            size_bytes=size_bytes,
            pdf_version=None,
            page_count=None,
            encrypted=False,
            has_eof=False,
            metadata={},
            font_object_count=0,
            image_object_count=0,
            has_extractable_text_operators=False,
            is_duplicate_of=duplicate_of,
            validation_status="invalid_corrupted",
            validation_issues=issues,
        )

    pdf_version = header_match.group(1).decode("ascii")
    has_eof = b"%%EOF" in raw[-2048:]
    if not has_eof:
        issues.append("Missing %%EOF trailer marker in tail bytes.")

    encrypted = bool(re.search(rb"/Encrypt\b", raw))
    if encrypted:
        issues.append("Document contains /Encrypt dictionary (password/permission protected).")

    decompressed_objstms = _decompress_objstms(raw)
    searchable = raw + (b"\n" + decompressed_objstms if decompressed_objstms else b"")

    metadata: dict[str, str] = {}
    for key_bytes, val_bytes in INFO_FIELD_RE.findall(searchable):
        key = key_bytes.decode("ascii")
        decoded = _decode_pdf_text(val_bytes)
        if key not in metadata or (decoded and not metadata[key]):
            metadata[key] = decoded

    page_counts = [int(c) for c in PAGES_COUNT_RE.findall(searchable)]
    page_obj_count = len(PAGE_OBJ_RE.findall(searchable))
    page_count = max(page_counts) if page_counts else (page_obj_count or None)
    if page_count == 0 or page_count is None:
        issues.append("Could not resolve a positive page count.")

    font_count = len(FONT_OBJ_RE.findall(searchable))
    image_count = len(IMAGE_OBJ_RE.findall(searchable))
    has_text_ops = _detect_text_operators(raw)

    if encrypted:
        status = "unsupported_encrypted"
    elif not has_eof or page_count is None or page_count == 0:
        status = "warning_structural"
    elif duplicate_of:
        status = "duplicate"
    else:
        status = "valid"

    return PdfInspectionResult(
        document_id=document_id,
        filename=pdf_path.name,
        relative_path=rel_path,
        sha256=sha256,
        size_bytes=size_bytes,
        pdf_version=pdf_version,
        page_count=page_count,
        encrypted=encrypted,
        has_eof=has_eof,
        metadata=metadata,
        font_object_count=font_count,
        image_object_count=image_count,
        has_extractable_text_operators=has_text_ops,
        is_duplicate_of=duplicate_of,
        validation_status=status,
        validation_issues=issues,
    )


def inspect_directory(source_dir: Path) -> list[PdfInspectionResult]:
    """Discover and inspect all PDFs under source_dir."""
    pdfs = discover_pdfs(source_dir)
    seen_hashes: dict[str, str] = {}
    results: list[PdfInspectionResult] = []
    for idx, pdf_path in enumerate(pdfs, start=1):
        doc_id = f"doc-{idx:02d}"
        results.append(
            inspect_pdf_file(pdf_path, source_dir, document_id=doc_id, seen_hashes=seen_hashes)
        )
    return results


def build_manifest(
    source_dir: Path,
    *,
    classifications: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Build a structured dataset manifest combining automated inspection and verified findings."""
    inspections = inspect_directory(source_dir)
    profiles = classifications or {}
    documents: list[dict[str, Any]] = []

    for item in inspections:
        profile = profiles.get(item.sha256) or profiles.get(item.relative_path) or {}
        documents.append(
            {
                "document_id": item.document_id,
                "filename": item.filename,
                "relative_path": item.relative_path,
                "sha256": item.sha256,
                "size_bytes": item.size_bytes,
                "page_count": item.page_count,
                "pdf_version": item.pdf_version,
                "encrypted": item.encrypted,
                "metadata": item.metadata,
                "language": profile.get("language", "unknown"),
                "languages_detected": profile.get("languages_detected", []),
                "preliminary_type": profile.get("preliminary_type", "unknown"),
                "document_category": profile.get("document_category", "unknown"),
                "ocr_required": profile.get("ocr_required", "unknown"),
                "ocr_notes": profile.get("ocr_notes", "Requires visual and OCR verification."),
                "text_extraction_quality": profile.get("text_extraction_quality", "unknown"),
                "visual_and_table_characteristics": profile.get(
                    "visual_and_table_characteristics",
                    {
                        "has_tables": None,
                        "has_images_or_logos": item.image_object_count > 0,
                        "has_stamps": None,
                        "has_signatures": None,
                        "has_forms": None,
                        "has_diagrams": None,
                        "multi_column_or_special_layout": None,
                    },
                ),
                "validation_status": profile.get("validation_status", item.validation_status),
                "validation_issues": sorted(
                    set(item.validation_issues + profile.get("quality_notes", []))
                ),
                "selection_status": profile.get("selection_status", "unreviewed"),
                "selection_rationale": profile.get("selection_rationale", ""),
                "licence_status": profile.get("licence_status", "unknown"),
            }
        )

    total_pages = sum(doc["page_count"] or 0 for doc in documents)
    total_size = sum(doc["size_bytes"] for doc in documents)
    selected_count = sum(
        1 for doc in documents if str(doc["selection_status"]).startswith("selected")
    )

    return {
        "schema_version": "1.0.0",
        "project": "BharatDocs AI",
        "phase": "Phase 2 - Dataset Preparation & Validation",
        "generated_at_utc": datetime.now(UTC).isoformat(),
        "source_directory": str(source_dir),
        "summary": {
            "total_pdfs": len(documents),
            "total_pages": total_pages,
            "total_size_bytes": total_size,
            "duplicate_count": sum(1 for d in inspections if d.is_duplicate_of is not None),
            "encrypted_count": sum(1 for d in inspections if d.encrypted),
            "selected_count": selected_count,
            "target_selection_count": 5,
            "dataset_gaps": [
                "Target requested 2 scanned PDFs, but only 1 true scanned PDF exists in the "
                "source directory (Guntur District Notice)."
            ],
        },
        "documents": documents,
    }
