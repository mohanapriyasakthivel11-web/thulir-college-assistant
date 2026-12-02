# Thulir College Assistant

A document-grounded college information assistant. Answers come only from uploaded documents, each answer cites its file and page, and the assistant says "not found" when the documents don't contain the answer.

## Features

- Upload PDFs through the API, with chunks stored in PostgreSQL
- Keyword search with rarity weighting, returning one result per page
- Answers from Google Gemini, restricted to the retrieved pages, with `[n]` citations mapped to file and page
- Page-cited summaries of a chosen page range (up to 40 pages)
- Question log, with analytics on unanswered questions
- Two Streamlit pages: a student question page and an admin page

## Architecture

Streamlit (student and admin pages)
  -> FastAPI (REST endpoints in app/api/main.py)
    -> Search and grounding logic (app/core)
    -> PostgreSQL (documents, chunks, questions)
    -> Gemini API (answers and summaries)

## Setup

1. Create and activate a virtual environment, then install the pinned libraries:
   `py -m venv .venv`, `.\.venv\Scripts\Activate.ps1`, `pip install -r requirements.txt`
2. Install PostgreSQL 17 and create a database named `thulir`.
3. Create a `.env` file in the project root (never commit it):
   GEMINI_API_KEY=your_key
   DATABASE_URL=postgresql+psycopg://postgres:your_password@localhost:5432/thulir
4. Create the tables: run the schema file from `app/db/schema.sql`.
5. Place a PDF in `data/sample_docs/` and upload it through the API.

## Run

- Backend: `uvicorn app.api.main:app --reload` (docs at http://127.0.0.1:8000/docs)
- Student page: `streamlit run app/ui/student.py`
- Admin page: `streamlit run app/ui/admin.py --server.port 8502`
- Tests: `python -m pytest -v` (27 tests)

## Evaluation

Measured on 6 hand-checked questions from *The Joy of Computing using Python* (NPTEL, IIT Ropar). The expected page for each question was verified by reading it.

| Stage | Chunk size / overlap | Hit rate |
|---|---|---|
| Keyword count search | 80 / 15 | 4 of 6 (67%) |
| Keyword count search | 40 / 10 | 2 of 6 (33%) |
| Rarity weighting | 80 / 15 | 5 of 6 (83%) |
| Rarity weighting | 40 / 10 | 3 of 6 (50%) |

Six questions is a small sample. Treat these numbers as a first measurement, not proof of accuracy.

## Known limitations

- **Over-refusal:** when an explanation is split across chunk boundaries, the assistant can say "not found" even though the book covers the topic. This is deliberate: it refuses rather than guesses.
- **Summary accuracy:** summaries cite pages, but the model can misread a page. Each point should be checked against its page before use.
- **Character limit:** summaries stop at about 12,000 characters, so a 40-page range may use fewer pages. The response lists the pages actually used.
- **Language:** the tokenizer handles English letters only. Tamil questions are not supported yet.
- **Search method:** keyword matching misses synonyms and word endings. Embeddings would help, and are a future step.
- **Source records:** the NPTEL book was downloaded from a Google Drive link. The original NPTEL publication page is not yet recorded, so treat it as a learning copy.
- **Not official:** the sample documents are for learning and testing. The project does not state any official college rule, fee, or date.

## Data sources

See `data/sample_docs/SOURCES.md`. Third-party PDFs are not stored in this repository.