"""CLI script to validate PDFs and an optional dataset manifest JSON file."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from pdf_inspect import inspect_directory

REQUIRED_DOC_FIELDS = {
    "document_id",
    "filename",
    "relative_path",
    "sha256",
    "size_bytes",
    "page_count",
    "language",
    "preliminary_type",
    "document_category",
    "ocr_required",
    "visual_and_table_characteristics",
    "validation_status",
    "selection_status",
    "licence_status",
}


def validate_manifest_data(manifest: dict[str, object]) -> list[str]:
    """Validate structure and required fields of dataset-manifest.json."""
    errors: list[str] = []
    docs = manifest.get("documents")
    if not isinstance(docs, list) or not docs:
        return ["Manifest 'documents' must be a non-empty list."]

    seen_ids: set[str] = set()
    for idx, doc in enumerate(docs):
        if not isinstance(doc, dict):
            errors.append(f"Document at index {idx} is not an object.")
            continue
        missing = sorted(REQUIRED_DOC_FIELDS - set(doc.keys()))
        if missing:
            errors.append(f"Document {doc.get('document_id', idx)} missing fields: {missing}")
        doc_id = str(doc.get("document_id", ""))
        if doc_id in seen_ids:
            errors.append(f"Duplicate document_id: {doc_id}")
        seen_ids.add(doc_id)
        sha = str(doc.get("sha256", ""))
        if len(sha) != 64:
            errors.append(f"Document {doc_id} has invalid SHA-256 length: {len(sha)}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate source PDFs and manifest integrity.")
    parser.add_argument("--source", type=Path, default=Path(r"E:\indian-RAG-PDFs"))
    parser.add_argument(
        "--manifest",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "data" / "dataset-manifest.json",
    )
    args = parser.parse_args()

    inspections = inspect_directory(args.source)
    bad = [r for r in inspections if r.validation_status.startswith("invalid_")]
    if bad:
        print("Invalid PDFs detected:", [b.relative_path for b in bad])
        return 1

    if args.manifest.exists():
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        errors = validate_manifest_data(manifest)
        if errors:
            print("Manifest validation errors:", errors)
            return 1
        actual_hashes = {r.sha256 for r in inspections}
        manifest_hashes = {d["sha256"] for d in manifest["documents"]}
        if actual_hashes != manifest_hashes:
            print("Checksum mismatch between source PDFs and manifest.")
            return 1

    print(f"Validated {len(inspections)} PDFs and manifest successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

