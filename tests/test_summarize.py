# tests/test_summarize.py
import pytest

from app.core import summarize as summarize_module
from app.core.summarize import MAX_CHARS, build_summary_prompt, summarize


def test_unknown_mode_is_rejected():
    with pytest.raises(ValueError):
        summarize([{"page_number": 1, "text": "x"}], mode="long")


def test_empty_pages_return_not_found_without_calling_model(monkeypatch):
    def fail(*args, **kwargs):
        raise AssertionError("The model must not be called for empty pages.")

    monkeypatch.setattr(summarize_module.genai, "Client", fail)
    result = summarize([], mode="short")
    assert result["found"] is False
    assert result["pages_used"] == []


def test_prompt_labels_pages_and_respects_limit():
    chunks = [{"page_number": 2, "text": "b" * 100}, {"page_number": 1, "text": "a" * 100}]
    prompt, pages = build_summary_prompt(chunks, "short")
    assert "(page 1) aaa" in prompt
    assert pages == [1, 2]

    huge = [{"page_number": i, "text": "x" * 1000} for i in range(1, 40)]
    _, used = build_summary_prompt(huge, "short")
    assert len(used) < 39
    assert MAX_CHARS >= 1000 * len(used)