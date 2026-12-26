# Dataset Inventory (`E:\indian-RAG-PDFs`)

## 1. Summary Statistics

Inventory executed read-only against `E:\indian-RAG-PDFs` using [`scripts/dataset_inventory.py`](../scripts/dataset_inventory.py) and visual/page-text inspection.

| Metric | Value |
| --- | --- |
| **Source Directory** | `E:\indian-RAG-PDFs` |
| **Total PDFs Discovered** | `5` |
| **Total Pages** | `123` |
| **Total Size** | `9,037,412` bytes (`8.62 MiB`) |
| **Duplicate Files (SHA-256)** | `0` |
| **Missing / Empty (`0` bytes)** | `0` |
| **Corrupted / Unreadable PDFs** | `0` |
| **Encrypted / Password-Protected** | `0` |

---

## 2. File Inventory & Structural Metadata

| ID | Filename | Size (bytes) | Pages | PDF Ver | SHA-256 (prefix) | Producer / Creator (Metadata) |
| --- | --- | ---: | ---: | --- | --- | --- |
| `doc-01` | `CSIR-CDRI – Hindi Recruitment Advertisement 2026.pdf` | 1,356,280 | 70 | 1.7 | `d2595c17cfd2526b` | Microsoft® Word 2019 |
| `doc-02` | `CSIR-CRRI – Hindi Recruitment Advertisement.pdf` | 3,014,858 | 36 | 1.5 | `d0855f43d681dbe3` | `iLovePDF` |
| `doc-03` | `Guntur District – Land Acquisition Public Notice.pdf` | 2,661,799 | 5 | 1.7 | `19c2086edbfa67eb` | `HP Scan` / `HP Scan Extended Application` |
| `doc-04` | `Karnataka – KSLSA Section Officer Recruitment Notification.pdf` | 1,302,894 | 11 | 1.7 | `825638f81ac25c05` | `Microsoft: Print To PDF` (`Author: Gazette`) |
| `doc-05` | `Medak Government Notice-Telugu.pdf` | 701,581 | 1 | 1.7 | `5d4162c60cd6ac3b` | `Microsoft: Print To PDF` |

*(Full 64-character SHA-256 checksums and extracted metadata fields are recorded in `data/dataset-manifest.json`.)*

---

## 3. Classification & Quality Overview

| ID | Language(s) | Type | Category | Visual Elements | Text Extraction Quality | OCR Needed |
| --- | --- | --- | --- | --- | --- | --- |
| `doc-01` | Multilingual (Hindi, English) | Digital | Recruitment Advertisement | Tables, logos, watermark, annexure forms | English clean (pp. 36–70); Hindi legacy Devanagari glyph artifacts (pp. 1–35) | Partial / Optional (Hindi pages) |
| `doc-02` | Multilingual (Hindi, English) | Hybrid | Recruitment & Circular | Tables, logos, watermark, signatures, forms | Digital pp. 1–33 (Hindi glyph artifacts); Scanned pp. 34–36 (no body text) | Yes (pp. 34–36 mandatory; Hindi optional) |
| `doc-03` | Multilingual (English, Telugu) | Scanned | Land Acquisition Notice & Form-C | 14-col rotated-header tables, stamps, signatures, handwritten notes | `0` extractable characters | Yes (Full English + Telugu OCR) |
| `doc-04` | Multilingual (Kannada, minor English) | Digital | Gazette Recruitment Notification | State Emblem, multi-page tables | Unusable Kannada (`Nudi/Baraha` ASCII mapping); English terms clean | Yes (Kannada OCR or Nudi-to-Unicode) |
| `doc-05` | Telugu (minor English) | Digital | Government Press Release | Single-column official notice | Corrupted `ToUnicode` CMap (Devanagari/Arabic/NKo garbage); English clean | Yes (Telugu OCR) |

---

## 4. Duplicate, Corrupted & Unsupported Document Report

- **Duplicates:** None. All 5 files have distinct SHA-256 digests.
- **Corrupted / Empty:** None. All 5 files start with `%PDF-1.x`, end with `%%EOF`, and render cleanly.
- **Encrypted / Unsupported:** None. No `/Encrypt` dictionary is present in any file.
- **Structural / Content Anomalies:**
  - `doc-03` (`Guntur`): Original page `1/6` is omitted from the scanned PDF (pages begin at `2/6` and end at `6/6`); pages 4–5 duplicate the English/Telugu Form-C pages with minor stamp/signature placement differences.
  - `doc-01` (`CSIR-CDRI`): Page 5 table bottom border is clipped; p. 70 footer carries `CSIR-CDRI/02/2025` instead of `01/2026`.

