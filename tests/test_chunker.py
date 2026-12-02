# tests/test_chunker.py
import pytest

from app.core.chunker import chunk_pages, chunk_words, clean_text


def test_clean_text_collapses_whitespace():
    assert clean_text("  Exam   fee\n\nnotice  ") == "Exam fee notice"


def test_chunks_overlap_by_expected_words():
    words = [str(i) for i in range(10)]
    chunks = chunk_words(words, chunk_size=4, overlap=2)
    assert chunks[0] == "0 1 2 3"
    assert chunks[1] == "2 3 4 5"


def test_chunk_pages_keeps_page_numbers():
    pages = [
        {"page_number": 1, "text": "exam fee notice"},
        {"page_number": 2, "text": "attendance rule text"},
    ]
    chunks = chunk_pages(pages, chunk_size=2, overlap=0)
    assert chunks[0]["page_number"] == 1
    assert chunks[-1]["page_number"] == 2


def test_invalid_overlap_raises_error():
    with pytest.raises(ValueError):
        chunk_words(["a", "b"], chunk_size=2, overlap=2)