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

Retrieval was measured on hand-checked questions from *The Joy of Computing using Python* (NPTEL, IIT Ropar). For every question, the expected page was confirmed by reading that page in the book.

**Keyword search, 80-word chunks with 15-word overlap**

| Method | Questions | Hit rate |
|---|---|---|
| Keyword count | 6 | 67% (4 of 6) |
| Keyword count with rarity weighting | 6 | 83% (5 of 6) |
| Keyword count with rarity weighting | 11 | 82% (9 of 11) |

**Semantic search (multilingual MiniLM embeddings), same 80-word chunks, same 11 questions**

| Method | Questions | Hit rate |
|---|---|---|
| Embedding similarity | 11 | 73% (8 of 11) |

On this book and these questions, rarity-weighted keyword search scored higher than embedding similarity. The embedding model matched broad topics (such as dates or games) but missed specific wording, while keyword weighting used the rare terms in each question. The sample is small, so this is a measured result for this project, not a general claim about the two methods.

The 6-question rows and the 11-question rows use different question sets, so compare methods only within the same set.

Retrieval is currently keyword-based, with rarity weighting as the default. Embedding search is implemented in `app/core/semantic.py` and is available for further testing.

Six to eleven questions is a small sample. Treat these numbers as a first measurement, not proof of accuracy.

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

- **Notice tracker:** demonstrated only on a local test file. Monitoring a real notice page needs a permission-checked source and no more than one request per day.
Duplicate documents: uploading the same filename replaces the old copy and its chunks.
Environment: DATABASE_URL and GEMINI_API_KEY must be set in .env before the backend starts.
Notice tracker scope: demonstrated only on a local test file. Real monitoring needs a permission-checked source and no more than one request per day.
Temp storage: uploads use the system temp folder, so a full drive makes uploads fail

1. Demo questions and results (under a "Demo" heading):

"How many courses can be in one semester?" → cited answer, siet_regulations_2021_ug.pdf
"Information Technology credits for regular programme" → "165 to 170", cited
"What is the minimum number of credits for Information Technology" → not found, a known retrieval miss
"What is the attendance note?" (with test_notice.pdf) → cited answer
"What is the attendance value?" → not found, correctly, because the notice has no value

2. Known limitations (add these to the existing list):

Keyword search can miss a table row when the question doesn't use its exact terms.
Searching "All documents" at once can rank a large document above a small one, so select a document first.
Page numbers come from the PDF text extraction. Check them in a viewer before relying on a citation, since numbering can differ.
Only the documents actually uploaded are searched. The assistant has no knowledge of hostel, leave, or staff rules unless those documents are added.
The C: drive was short of space during uploads, so temporary files are written to D:. Document this as a setup step.