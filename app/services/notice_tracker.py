# app/services/notice_tracker.py
# Detects whether a page's visible text has changed since the last check.

import hashlib

import requests
from bs4 import BeautifulSoup
from sqlalchemy import text

from app.db.connection import get_engine

USER_AGENT = "ThulirNoticeTracker/0.1 (learning project; contact: student)"


def fetch_page(url):
    """Download the page HTML. Times out after 10 seconds and raises on HTTP errors."""
    response = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=10)
    response.raise_for_status()
    return response.text


def visible_text(html):
    """Return the readable text of an HTML page, with tags removed and spacing normalised."""
    soup = BeautifulSoup(html, "html.parser")
    return " ".join(soup.get_text(separator=" ", strip=True).split())


def hash_text(text_value):
    """Return a SHA-256 fingerprint of the text."""
    return hashlib.sha256(text_value.encode("utf-8")).hexdigest()


def latest_hash(url):
    """Return the hash from the most recent check of this URL, or None if never checked."""
    with get_engine().connect() as conn:
        row = conn.execute(
            text("SELECT content_hash FROM page_checks WHERE url = :u ORDER BY id DESC LIMIT 1"),
            {"u": url},
        ).first()
    return row[0] if row else None


def save_check(url, content_hash):
    """Store one check, so the next run has something to compare against."""
    with get_engine().begin() as conn:
        conn.execute(
            text("INSERT INTO page_checks (url, content_hash) VALUES (:u, :h)"),
            {"u": url, "h": content_hash},
        )


def check_for_change(url, fetcher=fetch_page):
    """Fetch the page, compare its text fingerprint with the last check, and save this check."""
    content_hash = hash_text(visible_text(fetcher(url)))
    previous = latest_hash(url)
    save_check(url, content_hash)
    return {
        "url": url,
        "first_check": previous is None,
        "changed": previous is not None and previous != content_hash,
        "content_hash": content_hash,
    }
def latest_check(url):
    """Return the most recent saved check for this URL, or None."""
    with get_engine().connect() as conn:
        row = conn.execute(
            text("SELECT content_hash, checked_at FROM page_checks WHERE url = :u ORDER BY id DESC LIMIT 1"),
            {"u": url},
        ).first()
    if row is None:
        return None
    return {"content_hash": row[0], "checked_at": str(row[1])}