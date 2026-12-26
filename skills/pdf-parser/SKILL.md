---
name: pdf-parser
description: Parse technical PDF documents (datasheets, manuals, register maps, protocol specs). Extracts Chinese/English text, tables, and metadata into Markdown with an OCR fallback for scanned or corrupted text layers. Use when a PDF's technical content needs to be extracted or verified.
---

# PDF Protocol Document Parser

## Overview

`pdf-parser` extracts Chinese/English technical PDFs (datasheets, user manuals, register maps, protocol specifications) into structured Markdown that an AI agent can read efficiently. It handles tables, corrupted text layers, and scanned pages via OCR fallback.

## When to use

Trigger this skill when:

- The user references a `.pdf` file and asks about its content.
- A technical datasheet, protocol spec, or register map needs to be parsed.
- PDF text extraction fails due to encoding problems or NUL characters.
- Tables in a PDF need to be extracted as structured data.
- The PDF may be scanned (no text layer).

Do not trigger for simple PDF operations such as merging, splitting, or rotating pages.

## How to use

### 1. Install dependencies (one-time per machine)

Required Python packages: `pdfplumber`, `pypdf`. Optional OCR stack: `pytesseract`, `pdf2image`.

```bash
python <skill_dir>/scripts/pdf_parser_v2.py setup .
# Optional proxy (default: no proxy):
python <skill_dir>/scripts/pdf_parser_v2.py setup . --proxy http://127.0.0.1:7890
```

`--proxy ""` disables the proxy (the default). If `HTTPS_PROXY` is set in the environment it is used unless overridden on the command line.

System packages for OCR (must be installed separately):

- `tesseract-ocr` (with `tesseract-ocr-chi-sim` for Chinese OCR)
- `poppler-utils`

### 2. Extract PDF content

```bash
python <skill_dir>/scripts/pdf_parser_v2.py extract <file.pdf> -o <output_dir> --ocr auto
```

Parameters:

- `extract` — extract text and tables
- `<file.pdf>` — a PDF path, or a directory of PDFs
- `-o <output_dir>` — output directory for `.md`, `.txt`, `.json` files (default: `./parsed`)
- `--ocr auto` — OCR only when the text layer is empty or corrupted (default)
- `--ocr force` — OCR every page (for fully scanned documents)
- `--ocr off` — disable OCR (text layer only)
- `--clean` — clear previous generated output in the directory before extracting

### 3. Read the output

After extraction, read the Markdown file (`<stem>.md`) in the output directory. It contains:

- Page-by-page text organized by headings
- Tables rendered as Markdown tables
- OCR fallback pages clearly marked
- NUL character corruption annotations

### 4. Verify critical content

```bash
python <skill_dir>/scripts/pdf_parser_v2.py verify <file.pdf> --keywords keyword1 keyword2
```

This checks whether the extracted text covers the specified keywords. Useful for confirming that register names, parameter names, or protocol fields were extracted correctly.

## Expected output

The tool creates the following files:

- `<stem>.md` — Markdown with pages, tables, and OCR annotations (preferred reading format)
- `<stem>.txt` — Plain text (compatibility)
- `<stem>.json` — Structured data with quality metrics
- `_SUMMARY.md` — Index of parsed PDFs in the output directory

## Notes

- The `.md` file is the preferred reading format: it preserves table structure and OCR annotations.
- For PDFs with corrupted text layers (NUL characters), OCR supplement text is appended with clear labeling.
- MD5 hash of the source PDF is recorded for version tracking.
- Install `tesseract-ocr` and `tesseract-ocr-chi-sim` for full Chinese OCR capability.
- Third-party Python packages are installed by the user's Python environment and are not bundled with this skill.
