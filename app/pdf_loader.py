"""Extract text from a PDF, page by page, using pypdf.

Returns [(page_number, text), ...] with 1-based page numbers.
Raises ValueError with a human-readable message for the cases the API
must report as a 400 (empty / unreadable / scanned-image PDF).
"""
from __future__ import annotations

import io

from pypdf import PdfReader


def extract_pages(pdf_bytes: bytes, max_pages: int = 100) -> list[tuple[int, str]]:
    try:
        reader = PdfReader(io.BytesIO(pdf_bytes))
    except Exception as exc:  # corrupt file, not a PDF at all
        raise ValueError(f"Could not read this file as a PDF: {exc}") from exc
    if len(reader.pages) == 0:
        raise ValueError("The PDF has no pages.")
    if len(reader.pages) > max_pages:
        raise ValueError(
            f"The PDF has {len(reader.pages)} pages, above the limit of {max_pages}.")
    pages: list[tuple[int, str]] = []
    for i, page in enumerate(reader.pages, start=1):
        try:
            text = page.extract_text() or ""
        except Exception:
            text = ""
        pages.append((i, text))
    total_chars = sum(len(t) for _, t in pages)
    if total_chars < 20:
        raise ValueError(
            "No readable text was found in this PDF. It may be a scanned "
            "image-only PDF — this app does not do OCR. Try a text-based PDF.")
    return pages
