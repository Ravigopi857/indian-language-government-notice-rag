"""CLI script to inventory PDFs in a source directory and print summary JSON."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from pdf_inspect import inspect_directory


def main() -> int:
    parser = argparse.ArgumentParser(description="Inventory source PDFs without modifying them.")
    parser.add_argument(
        "--source",
        type=Path,
        default=Path(r"E:\indian-RAG-PDFs"),
        help="Path to the external source PDF directory.",
    )
    args = parser.parse_args()

    results = inspect_directory(args.source)
    payload = {
        "source_directory": str(args.source),
        "total_pdfs": len(results),
        "total_pages": sum(r.page_count or 0 for r in results),
        "total_size_bytes": sum(r.size_bytes for r in results),
        "documents": [r.to_dict() for r in results],
    }
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

