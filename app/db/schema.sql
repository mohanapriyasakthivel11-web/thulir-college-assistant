-- app/db/schema.sql
-- Tables for documents and their chunks.

CREATE TABLE IF NOT EXISTS documents (
    id SERIAL PRIMARY KEY,
    filename TEXT NOT NULL UNIQUE,
    source_url TEXT,
    added_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS chunks (
    id SERIAL PRIMARY KEY,
    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    page_number INTEGER NOT NULL,
    text TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS questions (
    id SERIAL PRIMARY KEY,
    question TEXT NOT NULL,
    found BOOLEAN NOT NULL,
    filename TEXT,
    asked_at TIMESTAMP DEFAULT NOW()
);
CREATE TABLE IF NOT EXISTS page_checks (
    id SERIAL PRIMARY KEY,
    url TEXT NOT NULL,
    content_hash TEXT NOT NULL,
    checked_at TIMESTAMP DEFAULT NOW()
);