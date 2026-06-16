#!/usr/bin/env python3
"""Extract clean lecture text from TXT, PDF, DOCX, or PPTX files.

Default output intentionally omits page/slide markers because this skill's
review answers should not include page numbers unless requested.
"""

from __future__ import annotations

import argparse
import pathlib
import re
import sys


def clean_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip() + "\n"


def extract_txt(path: pathlib.Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def extract_pdf(path: pathlib.Path, include_markers: bool) -> str:
    try:
        import pypdf

        reader = pypdf.PdfReader(str(path))
        parts: list[str] = []
        for idx, page in enumerate(reader.pages, start=1):
            if include_markers:
                parts.append(f"--- Page {idx} ---")
            parts.append(page.extract_text() or "")
        return "\n\n".join(parts)
    except Exception:
        pass

    try:
        import pdfplumber

        parts = []
        with pdfplumber.open(path) as pdf:
            for idx, page in enumerate(pdf.pages, start=1):
                if include_markers:
                    parts.append(f"--- Page {idx} ---")
                parts.append(page.extract_text() or "")
        return "\n\n".join(parts)
    except Exception:
        pass

    try:
        import fitz  # PyMuPDF
    except Exception as exc:  # pragma: no cover - depends on local env
        raise SystemExit("PDF extraction requires pypdf, pdfplumber, or PyMuPDF (`fitz`).") from exc

    parts: list[str] = []
    doc = fitz.open(path)
    for idx, page in enumerate(doc, start=1):
        if include_markers:
            parts.append(f"--- Page {idx} ---")
        parts.append(page.get_text("text"))
    return "\n\n".join(parts)


def extract_docx(path: pathlib.Path) -> str:
    try:
        from docx import Document
    except Exception as exc:  # pragma: no cover
        raise SystemExit("DOCX extraction requires python-docx.") from exc

    doc = Document(path)
    parts: list[str] = []
    for paragraph in doc.paragraphs:
        if paragraph.text.strip():
            parts.append(paragraph.text)
    for table in doc.tables:
        for row in table.rows:
            cells = [" ".join(cell.text.split()) for cell in row.cells]
            if any(cells):
                parts.append(" | ".join(cells))
    return "\n".join(parts)


def extract_pptx(path: pathlib.Path, include_markers: bool) -> str:
    try:
        from pptx import Presentation
    except Exception as exc:  # pragma: no cover
        raise SystemExit("PPTX extraction requires python-pptx.") from exc

    prs = Presentation(path)
    parts: list[str] = []
    for idx, slide in enumerate(prs.slides, start=1):
        if include_markers:
            parts.append(f"--- Slide {idx} ---")
        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text.strip():
                parts.append(shape.text)
    return "\n".join(parts)


def extract(path: pathlib.Path, include_markers: bool) -> str:
    suffix = path.suffix.lower()
    if suffix == ".txt":
        return extract_txt(path)
    if suffix == ".pdf":
        return extract_pdf(path, include_markers)
    if suffix == ".docx":
        return extract_docx(path)
    if suffix == ".pptx":
        return extract_pptx(path, include_markers)
    raise SystemExit(f"Unsupported file type: {suffix}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=pathlib.Path)
    parser.add_argument("-o", "--output", type=pathlib.Path)
    parser.add_argument("--include-markers", action="store_true")
    args = parser.parse_args()

    text = clean_text(extract(args.input, args.include_markers))
    if args.output:
        args.output.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
