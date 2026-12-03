# tests/test_notice_tracker.py
from app.services import notice_tracker as tracker


def test_identical_text_gives_same_hash():
    assert tracker.hash_text("Fee deadline: December 10.") == tracker.hash_text("Fee deadline: December 10.")


def test_changed_word_gives_different_hash():
    assert tracker.hash_text("Fee deadline: December 10.") != tracker.hash_text("Fee deadline: December 15.")


def test_visible_text_ignores_tags():
    html = "<html><body><h1>Exam Circular</h1><p>Fee deadline: December 10.</p></body></html>"
    assert tracker.visible_text(html) == "Exam Circular Fee deadline: December 10."


def test_first_check_is_not_reported_as_changed(monkeypatch):
    monkeypatch.setattr(tracker, "latest_hash", lambda url: None)
    monkeypatch.setattr(tracker, "save_check", lambda url, h: None)
    result = tracker.check_for_change("http://x", fetcher=lambda url: "<p>a</p>")
    assert result["first_check"] is True
    assert result["changed"] is False


def test_change_is_detected_against_previous_hash(monkeypatch):
    monkeypatch.setattr(tracker, "latest_hash", lambda url: tracker.hash_text("old"))
    monkeypatch.setattr(tracker, "save_check", lambda url, h: None)
    result = tracker.check_for_change("http://x", fetcher=lambda url: "<p>new</p>")
    assert result["changed"] is True