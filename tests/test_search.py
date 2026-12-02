# tests/test_search.py
from app.core.search import search_chunks, tokenize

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