# app/services/query.py
# Reads documents and chunks from PostgreSQL for the API.

from sqlalchemy import text

from app.db.connection import get_engine


def list_documents():
    """Return every stored document with its source URL and date added."""
    with get_engine().connect() as conn:
        rows = conn.execute(
            text("SELECT filename, source_url, added_at FROM documents ORDER BY added_at")
        ).mappings().all()
    return [dict(row) for row in rows]


def load_chunks(filename=None):
    """Return stored chunks, optionally limited to one document."""
    sql = (
        "SELECT d.filename, c.page_number, c.text "
        "FROM chunks c JOIN documents d ON d.id = c.document_id"
    )
    params = {}
    if filename:
        sql += " WHERE d.filename = :f"
        params["f"] = filename
    with get_engine().connect() as conn:
        rows = conn.execute(text(sql), params).mappings().all()
    return [dict(row) for row in rows]

def log_question(question, found, filename=None):
    """Save one student question and whether the documents answered it."""
    with get_engine().begin() as conn:
        conn.execute(
            text("INSERT INTO questions (question, found, filename) VALUES (:q, :f, :n)"),
            {"q": question, "f": found, "n": filename},
        )


def all_questions():
    """Return every logged question, oldest first."""
    with get_engine().connect() as conn:
        rows = conn.execute(
            text("SELECT question, found, filename, asked_at FROM questions ORDER BY asked_at")
        ).mappings().all()
    return [dict(row) for row in rows]