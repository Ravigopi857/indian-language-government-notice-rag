# Dataset Validation & OCR Feasibility

## 1. Visual Inspection Findings

Representative pages (including start, middle, and trailing annexure pages) were visually rendered and compared against extracted page text for all 5 documents in `E:\indian-RAG-PDFs`:

- **`doc-01` (`CSIR-CDRI – Hindi Recruitment Advertisement 2026.pdf`, 70 pp.):**
  - Pages 1–35 present the Hindi advertisement (green background); pages 36–70 present the parallel English version (white background with institute watermark).
  - Contains CSIR/CDRI logos, boxed multi-column eligibility/pay tables, and fillable annexure forms (pp. 66–70).
  - **Issues:** Page 5 table bottom border clips slightly; minor English typos (`vacany` p. 37, `one veal'` p. 69); page 70 header states `CSIR-CDRI/02/2025`. Hindi extracted text has Devanagari glyph-order/encoding artifacts (`विन्दी अविकारी`, `र्ें`, `सिंस्थान`).

- **`doc-02` (`CSIR-CRRI – Hindi Recruitment Advertisement.pdf`, 36 pp.):**
  - Confirmed **hybrid PDF**: pages 1–33 are digitally generated (Hindi + English exam tables, diagonal watermark, annexures), whereas **pages 34–36 are embedded scanned images** of CSIR tie-breaking circular `No. 5-1(211)/2014-PD` (dated `30.05.2023`) bearing handwritten signatures and an image-only `Annexure-I` table.
  - Extracted text on pp. 34–36 contains only the overlaid digital footer (`Page 34 of 36`, etc.) and zero circular body text.

- **`doc-03` (`Guntur District – Land Acquisition Public Notice.pdf`, 5 pp.):**
  - Confirmed **scanned PDF** (`HP Scan` raster images, `0` extractable characters).
  - Page 1: English Collector proceedings (`Rc.No.3200/2019-G1`); Page 2 & 4: English `Form-C`; Page 3 & 5: Telugu `ఫారం-సి`.
  - **Issues:** Page `1/6` is missing (PDF covers `2/6` to `6/6`); rotated/vertical column headers in the 14-column Schedule table; overlapping blue/green wet-ink stamps, handwritten date edits, checkmarks, and faint stamp impressions on p. 4.

- **`doc-04` (`Karnataka – KSLSA Section Officer Recruitment Notification.pdf`, 11 pp.):**
  - Visually crisp **digital** Karnataka Special Gazette (`Part-V, No. 287`, `16 April 2026`) with State Emblem and structured reservation/syllabus/certificate tables.
  - **Critical Encoding Issue:** Kannada glyphs use legacy Nudi/Baraha ASCII-mapped font encoding (`PÀ£ÁðlPÀ gÁdå...`), rendering extracted text completely unusable for Kannada RAG without OCR or legacy-font transliteration.

- **`doc-05` (`Medak Government Notice-Telugu.pdf`, 1 p.):**
  - Visually crisp **digital** single-column Telugu press note (`పత్రికా ప్రకటన`, `21-12-2026`, `0` raster images).
  - **Critical Encoding Issue:** Broken `ToUnicode` CMap maps Telugu glyphs to corrupted Devanagari/Arabic/NKo codepoints (`పऴڒޒ ऴపకటన`), requiring Telugu OCR despite being digitally generated.

---

## 2. OCR Feasibility & Language Support Assessment

| Component | Local Availability | Details & Limitations |
| --- | --- | --- |
| `pytesseract` (`0.3.13`) | Installed (Python wrapper only) | Requires native `tesseract.exe` binary, which is **not installed**. |
| `Pillow` (`11.1.0`), `opencv-python` (`4.11.0.86`) | Installed | Available for image preprocessing in Phase 3+. |
| `tesseract.exe` + traineddata (`hin`, `tel`, `kan`, `eng`) | **Not installed** | Neither `tesseract` on `PATH` nor `C:\Program Files\Tesseract-OCR` exists. |
| PDF-to-image (`pymupdf`/`fitz`, `pdf2image`, `poppler`/`pdftoppm`) | **Not installed** | Required to rasterize PDF pages before passing to an OCR engine. |
| `easyocr` / `paddleocr` | **Not installed** | Heavy deep-learning dependencies; intentionally not installed in Phase 2. |
| Windows `Windows.Media.Ocr.OcrEngine` | Installed (`en-GB`, `en-US` only) | **Missing Hindi (`hi`), Telugu (`te`), and Kannada (`kn`)** language packs. |

**OCR Test Execution Outcome:** Because neither Tesseract OCR (with `hin`/`tel`/`kan` traineddata) nor a PDF rasterizer (`poppler`/`pymupdf`) is installed locally—and Phase 2 prohibits downloading models or installing heavy dependencies—OCR inference could not be executed or benchmarked in this phase. No OCR accuracy is claimed.

---

## 3. Recommended Initial 5-Document Dataset & Gap Report

### Target vs. Actual Source Composition

| Target Requirement | Available in `E:\indian-RAG-PDFs` | Status |
| --- | --- | --- |
| 2 Scanned PDFs | **1 Scanned PDF** (`doc-03`: Guntur) | **Gap (-1 scanned PDF)** |
| 2 Digital PDFs | **3 Digital PDFs** (`doc-01`, `doc-04`, `doc-05`) | Met (+1 digital PDF) |
| 1 Hybrid PDF | **1 Hybrid PDF** (`doc-02`: CSIR-CRRI) | Met |
| Telugu, Hindi, Kannada coverage | Hindi (`doc-01`, `doc-02`), Telugu (`doc-03`, `doc-05`), Kannada (`doc-04`), English (`doc-01`–`doc-05`) | Met |

### Recommended Selection

All **5** authentic government PDFs in `E:\indian-RAG-PDFs` are recommended as the initial dataset because every file is structurally valid, unique, rich in real government structures, and exposes the exact encoding challenges our Phase 3 ingestion pipeline must handle:

1. **`doc-03` (`Guntur District – Land Acquisition Public Notice.pdf`)** — **Scanned** (English + Telugu; stamps, signatures, handwritten notes, 14-column table).
2. **`doc-02` (`CSIR-CRRI – Hindi Recruitment Advertisement.pdf`)** — **Hybrid** (Hindi + English; 33 digital pages + 3 scanned circular pages).
3. **`doc-01` (`CSIR-CDRI – Hindi Recruitment Advertisement 2026.pdf`)** — **Digital** (Hindi + English; 70 pages, parallel bilingual layout, tables, forms).
4. **`doc-04` (`Karnataka – KSLSA Section Officer Recruitment Notification.pdf`)** — **Digital** (Kannada + English; Karnataka Gazette, legacy Nudi font encoding).
5. **`doc-05` (`Medak Government Notice-Telugu.pdf`)** — **Digital** (Telugu + English; broken `ToUnicode` CMap requiring OCR fallback).

### Remaining Gaps for Phase 3

1. **Missing 2nd Scanned PDF:** Source directory contains only 1 scanned PDF (`doc-03`). To meet a strict `2 scanned / 2 digital / 1 hybrid` split, add 1 genuine scanned Hindi or Kannada government document before Phase 3 evaluation.
2. **Local OCR Toolchain:** Install `tesseract-ocr` (`eng`, `hin`, `tel`, `kan` traineddata) and a lightweight PDF rasterizer (`pymupdf` or `poppler`) prior to Phase 3 ingestion.
3. **Licence Provenance:** Explicit reuse/redistribution licence metadata is absent from all 5 files (`licence_status: "unknown"`).

