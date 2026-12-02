# tests/test_pdf_reader.py
import pymupdf
import pytest

from app.core.pdf_reader import extract_pages


def make_pdf(path, page_texts):
    """Create a small PDF with one page per text item, for testing."""
    doc = pymupdf.open()
    for text in page_texts:
        page = doc.new_page()
        page.insert_text((72, 72), text)
    doc.save(path)
    doc.close()


def test_extracts_each_page_with_its_number(tmp_path):
    pdf_file = tmp_path / "sample.pdf"
    make_pdf(pdf_file, ["Exam fee test text", "Attendance test text"])

    pages = extract_pages(pdf_file)

    assert len(pages) == 2
    assert pages[0]["page_number"] == 1
    assert "Exam fee" in pages[0]["text"]
    assert pages[1]["page_number"] == 2


def test_missing_file_raises_error(tmp_path):
    with pytest.raises(FileNotFoundError):
        extract_pages(tmp_path / "missing.pdf")