# tests/test_search.py
from app.core.search import (
    build_word_weights,
    search_chunks,
    tokenize,
    weighted_search,
)

CHUNKS = [
    {"page_number": 1, "text": "Exam fee notice for the semester"},
    {"page_number": 2, "text": "Attendance rule text for students"},
]


def test_tokenize_removes_stop_words_and_punctuation():
    assert tokenize("What is the exam fee?") == ["exam", "fee"]


def test_best_match_comes_first():
    results = search_chunks("what is the exam fee", CHUNKS)
    assert results[0]["page_number"] == 1
    assert results[0]["score"] == 2


def test_unrelated_question_returns_nothing():
    assert search_chunks("hostel curfew timings", CHUNKS) == []


def test_empty_question_returns_nothing():
    assert search_chunks("the", CHUNKS) == []


def test_rare_word_outweighs_common_word():
    chunks = [
        {"page_number": 1, "text": "python list"},
        {"page_number": 2, "text": "python loop"},
        {"page_number": 3, "text": "python magic"},
    ]
    weights = build_word_weights(chunks)
    assert weights["magic"] > weights["python"]


def test_weighted_search_returns_one_result_per_page():
    chunks = [
        {"page_number": 1, "text": "magic square magic"},
        {"page_number": 1, "text": "magic square again"},
        {"page_number": 2, "text": "python list"},
        {"page_number": 3, "text": "python loop"},
        {"page_number": 4, "text": "python dictionary"},
        {"page_number": 5, "text": "python string"},
    ]
    results = weighted_search("magic square", chunks)
    pages = [r["page_number"] for r in results]
    assert pages == [1]


def test_two_chunk_document_still_matches():
    chunks = [
        {"page_number": 1, "text": "exam fee notice"},
        {"page_number": 2, "text": "attendance note rule"},
    ]
    results = weighted_search("attendance note", chunks)
    assert results[0]["page_number"] == 2