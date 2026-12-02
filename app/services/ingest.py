# app/services/ingest.py
# Stores a PDF's chunks in PostgreSQL, replacing any earlier copy of the same document.

from sqlalchemy import text

from app.core.chunker import chunk_pages
from app.core.pdf_reader import extract_pages
from app.db.connection import get_engine


def ingest_pdf(pdf_path, filename, source_url=None, chunk_size=80, overlap=15):
    """Store the document and its chunks. Returns the number of chunks saved."""
    chunks = chunk_pages(extract_pages(pdf_path), chunk_size, overlap)

    engine = get_engine()
    with engine.begin() as conn:
        # Remove the old copy first. ON DELETE CASCADE also removes its chunks.
        conn.execute(text("DELETE FROM documents WHERE filename = :f"), {"f": filename})

        doc_id = conn.execute(
            text("INSERT INTO documents (filename, source_url) VALUES (:f, :u) RETURNING id"),
            {"f": filename, "u": source_url},
        ).scalar()

        conn.execute(
            text("INSERT INTO chunks (document_id, page_number, text) VALUES (:d, :p, :t)"),
            [{"d": doc_id, "p": c["page_number"], "t": c["text"]} for c in chunks],
        )
    return len(chunks)