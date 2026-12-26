"""Generate data/dataset-manifest.json from E:\\indian-RAG-PDFs and verified inspection findings."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from pdf_inspect import build_manifest

VERIFIED_CLASSIFICATIONS: dict[str, dict[str, Any]] = {
    "d2595c17cfd2526be9e20bb76aec029b81befd448580a16b9e23e6aa970fbfe5": {
        "language": "multilingual",
        "languages_detected": ["Hindi", "English"],
        "preliminary_type": "digital",
        "document_category": "recruitment",
        "ocr_required": "partial_optional",
        "ocr_notes": (
            "English section (pp. 36-70) extracts cleanly; Hindi section (pp. 1-35) has legacy "
            "Devanagari glyph/encoding mapping artifacts (e.g., 'विन्दी अविकारी', 'र्ें') that "
            "benefit from font normalization or Hindi OCR."
        ),
        "text_extraction_quality": "mixed_hindi_encoding_artifacts_english_clean",
        "visual_and_table_characteristics": {
            "has_tables": True,
            "has_images_or_logos": True,
            "has_stamps": False,
            "has_signatures": False,
            "has_forms": True,
            "has_diagrams": False,
            "multi_column_or_special_layout": True,
        },
        "validation_status": "valid_with_warnings",
        "quality_notes": [
            "Page 5 table bottom border is clipped.",
            "Minor source typos on English pages (p. 37 'vacany', p. 69 'one veal').",
            "Page 70 header shows 'CSIR-CDRI/02/2025' instead of '01/2026'.",
        ],
        "selection_status": "selected",
        "selection_rationale": (
            "Selected as Digital #1 (Hindi+English): rich 70-page bilingual CSIR recruitment "
            "notification with complex tables, logos, watermark, and annexure forms."
        ),
        "licence_status": "unknown",
    },
    "d0855f43d681dbe38aa59b3443f062be0c661f76db5f0371730f4c7268c0f624": {
        "language": "multilingual",
        "languages_detected": ["Hindi", "English"],
        "preliminary_type": "hybrid",
        "document_category": "recruitment_and_circular",
        "ocr_required": "yes_partial_scanned_pages",
        "ocr_notes": (
            "Pages 1-33 are digital (Hindi sections show minor Devanagari CMap/ligature artifacts; "
            "English annexures pp. 32-33 extract cleanly). Pages 34-36 are scanned CSIR circular "
            "images with zero extractable body text and require OCR."
        ),
        "text_extraction_quality": "hybrid_digital_plus_scanned_pages_34_to_36",
        "visual_and_table_characteristics": {
            "has_tables": True,
            "has_images_or_logos": True,
            "has_stamps": False,
            "has_signatures": True,
            "has_forms": True,
            "has_diagrams": False,
            "multi_column_or_special_layout": True,
        },
        "validation_status": "valid_with_warnings",
        "quality_notes": [
            "Pages 34-36 contain embedded scanned circular images with signatures and table.",
            "Hindi digital text shows minor glyph/matra substitutions (e.g., 'दहंिी', 'दिज्ञापन').",
        ],
        "selection_status": "selected",
        "selection_rationale": (
            "Selected as Hybrid #1 (Hindi+English): genuine hybrid PDF combining 33 digital pages "
            "with 3 scanned circular pages containing signatures and tie-breaking rules table."
        ),
        "licence_status": "unknown",
    },
    "19c2086edbfa67ebf32dbc357b0dfe36173858fb57191f2d0d085ae979bc4212": {
        "language": "multilingual",
        "languages_detected": ["English", "Telugu"],
        "preliminary_type": "scanned",
        "document_category": "government_notice_and_proceedings",
        "ocr_required": "yes_full",
        "ocr_notes": (
            "All 5 pages are HP Scan raster images with 0 extractable characters; requires "
            "bilingual English + Telugu OCR and table-aware parsing."
        ),
        "text_extraction_quality": "none_scanned_images_only",
        "visual_and_table_characteristics": {
            "has_tables": True,
            "has_images_or_logos": True,
            "has_stamps": True,
            "has_signatures": True,
            "has_forms": True,
            "has_diagrams": False,
            "multi_column_or_special_layout": True,
        },
        "validation_status": "valid_with_warnings",
        "quality_notes": [
            "Original page 1/6 is missing from the scan sequence (pages are stamped 2/6 to 6/6).",
            "Pages 4-5 repeat English and Telugu Form-C notices with minor stamp variations.",
            "Contains handwritten corrections, faint stamps, and rotated table column headers.",
        ],
        "selection_status": "selected",
        "selection_rationale": (
            "Selected as Scanned #1 (Telugu+English): authentic Guntur District land acquisition "
            "notice with wet-ink stamps, handwritten annotations, signatures, and schedules."
        ),
        "licence_status": "unknown",
    },
    "825638f81ac25c051a3574d7701a5d320e323ac41d686449d2c97d8098405390": {
        "language": "multilingual",
        "languages_detected": ["Kannada", "English"],
        "preliminary_type": "digital",
        "document_category": "gazette_recruitment_notification",
        "ocr_required": "yes_kannada_legacy_encoding",
        "ocr_notes": (
            "Digitally generated via Microsoft Print To PDF, but Kannada text uses legacy "
            "Nudi/Baraha ASCII-mapped font encoding (extracts as Latin-1 gibberish). Requires "
            "Kannada OCR or deterministic legacy-font-to-Unicode conversion."
        ),
        "text_extraction_quality": "unusable_kannada_legacy_font_english_clean",
        "visual_and_table_characteristics": {
            "has_tables": True,
            "has_images_or_logos": True,
            "has_stamps": False,
            "has_signatures": False,
            "has_forms": False,
            "has_diagrams": False,
            "multi_column_or_special_layout": True,
        },
        "validation_status": "valid_with_warnings",
        "quality_notes": [
            "Kannada text extracts as legacy ASCII/Latin-1 codepoints rather than Unicode.",
        ],
        "selection_status": "selected",
        "selection_rationale": (
            "Selected as Digital #2 (Kannada+English): official Karnataka Special Gazette "
            "recruitment notification with State Emblem and rich multi-page tables."
        ),
        "licence_status": "unknown",
    },
    "5d4162c60cd6ac3bf3f7895ab7e772ac70122878f5a7e3e6416e5b8fa2596f26": {
        "language": "Telugu",
        "languages_detected": ["Telugu", "English"],
        "preliminary_type": "digital",
        "document_category": "government_notice",
        "ocr_required": "yes_broken_tounicode_cmap",
        "ocr_notes": (
            "Digitally generated via Microsoft Print To PDF (0 raster images), but broken "
            "ToUnicode CMap emits corrupted Devanagari/Arabic/NKo codepoints for Telugu text. "
            "Requires Telugu OCR for usable text extraction."
        ),
        "text_extraction_quality": "corrupted_tounicode_cmap_english_clean",
        "visual_and_table_characteristics": {
            "has_tables": False,
            "has_images_or_logos": False,
            "has_stamps": False,
            "has_signatures": False,
            "has_forms": False,
            "has_diagrams": False,
            "multi_column_or_special_layout": False,
        },
        "validation_status": "valid_with_warnings",
        "quality_notes": [
            "Telugu glyphs render cleanly visually, but ToUnicode mapping is corrupted.",
        ],
        "selection_status": "selected",
        "selection_rationale": (
            "Included as 5th available source PDF (Digital Telugu press note); visually clean and "
            "validates broken-CMap OCR routing (source lacks a 2nd true scanned PDF)."
        ),
        "licence_status": "unknown",
    },
}


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate data/dataset-manifest.json.")
    parser.add_argument("--source", type=Path, default=Path(r"E:\indian-RAG-PDFs"))
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "data" / "dataset-manifest.json",
    )
    args = parser.parse_args()

    manifest = build_manifest(args.source, classifications=VERIFIED_CLASSIFICATIONS)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote manifest for {manifest['summary']['total_pdfs']} PDFs to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
