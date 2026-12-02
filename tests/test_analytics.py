# tests/test_analytics.py
from app.services.analytics import summarize_questions


def test_summary_counts_unanswered_questions():
    rows = [
        {"question": "a", "found": True},
        {"question": "b", "found": False},
        {"question": "b", "found": False},
    ]
    summary = summarize_questions(rows)
    assert summary["total"] == 3
    assert summary["top_unanswered"][0] == {"question": "b", "times": 2}


def test_empty_log_returns_zero_summary():
    assert summarize_questions([]) == {"total": 0, "found_rate": 0.0, "top_unanswered": []}