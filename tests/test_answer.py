# tests/test_answer.py
from app.core.answer import NOT_FOUND_MESSAGE, answer_question, build_prompt


def test_no_results_returns_not_found_without_calling_api():
    assert answer_question("what is the exam fee", []) == NOT_FOUND_MESSAGE


def test_prompt_contains_page_and_source_number():
    results = [{"page_number": 1, "text": "Exam fee is testing only."}]
    prompt = build_prompt("what is the exam fee", results)
    assert "[1] (page 1)" in prompt
    assert "ONLY the sources" in prompt