# app/core/pdf_reader.py
# Reads a PDF and returns its text, one entry per page.

from pathlib import Path

import pymupdf


def extract_pages(pdf_path):
    """Return a list of {"page_number": int, "text": str}, one item per page."""
    path = Path(pdf_path)
    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {path}")

    pages = []
    with pymupdf.open(path) as doc:
        for index, page in enumerate(doc):
            text = page.get_text("text").strip()
            pages.append({"page_number": index + 1, "text": text})
    return pages