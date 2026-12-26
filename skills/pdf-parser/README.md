# pdf-parser

Turn technical PDFs — datasheets, manuals, register maps, protocol specifications — into structured Markdown that an AI agent can read reliably.

## Features

- Page-by-page text and table extraction to Markdown, plain text and JSON.
- Chinese/English text handling, including corrupted text layers that contain NUL characters.
- Optional OCR fallback for scanned pages or damaged text layers.
- Keyword verification to confirm that critical register names or protocol fields were extracted.
- A `_SUMMARY.md` index with quality metrics and source-PDF MD5.

## Requirements

- Python 3.9+ (tested on Python 3.14).
- Python packages: `pdfplumber`, `pypdf`. OCR extras: `pytesseract`, `pdf2image`.
- System packages for OCR: `tesseract-ocr`, `tesseract-ocr-chi-sim` (for Chinese), `poppler-utils`.

## Quick start

```bash
python scripts/pdf_parser_v2.py setup .
python scripts/pdf_parser_v2.py extract manual.pdf -o parsed --ocr auto
python scripts/pdf_parser_v2.py verify manual.pdf --keywords OUTPut SYSTem
```

By default the output directory is `./parsed`. The setup helper uses no proxy unless `--proxy` or `HTTPS_PROXY` is provided.

See [SKILL.md](SKILL.md) for parameters and notes.

## Tests

```bash
python scripts/pdf_parser_v2.py --help
```

The skill contains no bundled PDFs or extracted vendor content. Use it only with documents you are allowed to process.

## Provenance and license

Ported/adapted by Kayden Li from his earlier personal CodeBuddy skill workflow (AI-assisted) and sanitized for public release. No matching public upstream repository was located as of 2026-12-26; see [PROVENANCE.md](../../PROVENANCE.md). Original/adapted portions are [MIT](../../LICENSE) © 2026 Kayden Li. Third-party Python and system packages are installed separately under their own licenses.
