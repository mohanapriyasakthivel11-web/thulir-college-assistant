# tests/test_answer.py
from app.core import answer as answer_module
from app.core.answer import NOT_FOUND_MESSAGE, answer_question, build_prompt, build_response


def test_no_results_returns_not_found_without_calling_api():
    assert answer_question("what is the exam fee", []) == NOT_FOUND_MESSAGE


def test_prompt_contains_page_and_source_number():
    results = [{"page_number": 1, "text": "Exam fee is testing only."}]
    prompt = build_prompt("what is the exam fee", results)
    assert "[1] (page 1)" in prompt
    assert "ONLY the sources" in prompt


def test_build_response_never_calls_model_without_results(monkeypatch):
    def fail(*args, **kwargs):
        raise AssertionError("The model must not be called when no chunks match.")

    monkeypatch.setattr(answer_module.genai, "Client", fail)
    result = build_response("hostel curfew", [])
    assert result["found"] is False
    assert result["citations"] == []


def test_citation_maps_to_file_and_page(monkeypatch):
    monkeypatch.setattr(answer_module, "answer_question", lambda q, r: "The fee is set out here [2].")
    results = [
        {"filename": "a.pdf", "page_number": 1, "text": "x"},
        {"filename": "b.pdf", "page_number": 9, "text": "y"},
    ]
    result = build_response("fee", results)
    assert result["found"] is True
    assert result["citations"] == [
        {"source_number": 2, "filename": "b.pdf", "page_number": 9}
    ]


def test_uncited_answer_is_treated_as_not_found(monkeypatch):
    monkeypatch.setattr(answer_module, "answer_question", lambda q, r: "The fee is 500 rupees.")
    results = [{"filename": "a.pdf", "page_number": 1, "text": "x"}]
    result = build_response("fee", results)
    assert result["found"] is False