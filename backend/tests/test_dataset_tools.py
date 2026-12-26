"""Tests for Phase 2 read-only PDF inventory, validation, and manifest scripts."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from pdf_inspect import build_manifest, discover_pdfs, inspect_directory  # noqa: E402
from validate_dataset import validate_manifest_data  # noqa: E402


def _make_minimal_pdf(text: str = "BharatDocs Test", *, encrypted: bool = False) -> bytes:
    stream_body = f"BT /F1 12 Tf 72 720 Td ({text}) Tj ET".encode("latin-1")
    encrypt_entry = b" /Encrypt 4 0 R" if encrypted else b""
    return (
        b"%PDF-1.4\n"
        b"1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n"
        b"2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj\n"
        b"3 0 obj << /Type /Page /Parent 2 0 R /Resources << /Font << /F1 5 0 R >> >> "
        b"/Contents 6 0 R >> endobj\n"
        b"5 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj\n"
        b"6 0 obj << /Length "
        + str(len(stream_body)).encode("ascii")
        + b" >> stream\n"
        + stream_body
        + b"\nendstream endobj\n"
        b"trailer << /Root 1 0 R"
        + encrypt_entry
        + b" >>\n%%EOF\n"
    )


def test_discover_pdfs_recursive_and_sorted(tmp_path: Path) -> None:
    sub = tmp_path / "nested"
    sub.mkdir()
    (tmp_path / "b.pdf").write_bytes(_make_minimal_pdf("B"))
    (sub / "a.PDF").write_bytes(_make_minimal_pdf("A"))
    (tmp_path / "notes.txt").write_text("ignore", encoding="utf-8")

    found = discover_pdfs(tmp_path)
    assert [p.relative_to(tmp_path).as_posix() for p in found] == ["b.pdf", "nested/a.PDF"]


def test_discover_pdfs_missing_directory_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        discover_pdfs(tmp_path / "missing")


def test_inspect_directory_detects_valid_duplicate_empty_corrupt_encrypted(tmp_path: Path) -> None:
    valid_bytes = _make_minimal_pdf("Unique Government Notice")
    (tmp_path / "01_valid.pdf").write_bytes(valid_bytes)
    (tmp_path / "02_duplicate.pdf").write_bytes(valid_bytes)
    (tmp_path / "03_empty.pdf").write_bytes(b"")
    (tmp_path / "04_corrupt.pdf").write_bytes(b"NOT_A_PDF_HEADER")
    (tmp_path / "05_encrypted.pdf").write_bytes(_make_minimal_pdf("Secret", encrypted=True))

    original_hash = hashlib.sha256(valid_bytes).hexdigest()
    results = {r.filename: r for r in inspect_directory(tmp_path)}

    assert results["01_valid.pdf"].validation_status == "valid"
    assert results["01_valid.pdf"].page_count == 1
    assert results["01_valid.pdf"].has_extractable_text_operators is True
    assert results["01_valid.pdf"].sha256 == original_hash

    assert results["02_duplicate.pdf"].validation_status == "duplicate"
    assert results["02_duplicate.pdf"].is_duplicate_of == "01_valid.pdf"

    assert results["03_empty.pdf"].validation_status == "invalid_empty"
    assert results["04_corrupt.pdf"].validation_status == "invalid_corrupted"
    assert results["05_encrypted.pdf"].validation_status == "unsupported_encrypted"
    assert results["05_encrypted.pdf"].encrypted is True

    # Confirm source bytes were not modified
    assert hashlib.sha256((tmp_path / "01_valid.pdf").read_bytes()).hexdigest() == original_hash


def test_build_and_validate_manifest(tmp_path: Path) -> None:
    (tmp_path / "notice.pdf").write_bytes(_make_minimal_pdf("Public Notice"))
    manifest = build_manifest(tmp_path)

    assert manifest["summary"]["total_pdfs"] == 1
    assert manifest["documents"][0]["language"] == "unknown"
    assert manifest["documents"][0]["licence_status"] == "unknown"
    assert validate_manifest_data(manifest) == []

    # Invalid SHA-256 and duplicate ID detection
    bad_manifest = json.loads(json.dumps(manifest))
    bad_manifest["documents"][0]["sha256"] = "short"
    bad_manifest["documents"].append(dict(bad_manifest["documents"][0]))
    errors = validate_manifest_data(bad_manifest)
    assert any("invalid SHA-256" in err for err in errors)
    assert any("Duplicate document_id" in err for err in errors)

