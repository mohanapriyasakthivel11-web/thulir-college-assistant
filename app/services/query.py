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