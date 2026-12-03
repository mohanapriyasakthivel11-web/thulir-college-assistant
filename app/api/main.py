# app/api/main.py
# HTTP endpoints for the college assistant.

import tempfile
from pathlib import Path
from app.core.summarize import summarize
from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel


from app.core.answer import build_response
from app.core.search import weighted_search
from app.services.analytics import summarize_questions
from app.services.ingest import ingest_pdf
from app.services.query import all_questions, list_documents, load_chunks, log_question
from app.services.notice_tracker import check_for_change, latest_check


app = FastAPI(title="Thulir College Assistant")


class QuestionIn(BaseModel):
    question: str
    filename: str | None = None
    top_k: int = 3


@app.get("/health")
def health():
    """Confirm the server is running."""
    return {"status": "ok"}


@app.get("/documents")
def documents():
    """List the documents stored in the database."""
    return list_documents()


@app.post("/documents/upload")
async def upload(file: UploadFile = File(...), source_url: str | None = None):
    """Accept a PDF, store its chunks in PostgreSQL, and report how many were saved."""
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted.")

    contents = await file.read()
    if not contents.startswith(b"%PDF"):
        raise HTTPException(status_code=400, detail="File is not a valid PDF.")

    filename = Path(file.filename).name
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(contents)
        tmp_path = tmp.name

    try:
        chunk_count = ingest_pdf(tmp_path, filename, source_url)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Could not process PDF: {exc}")
    finally:
        Path(tmp_path).unlink(missing_ok=True)

    return {"filename": filename, "chunks_saved": chunk_count}


@app.post("/questions/ask")
def ask(body: QuestionIn):
    """Search the stored chunks and return a grounded answer with its sources."""
    if not body.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    chunks = load_chunks(body.filename)
    results = weighted_search(body.question, chunks, top_k=body.top_k)
    response = build_response(body.question, results)
    log_question(body.question, response["found"], body.filename)
    return {"question": body.question, **response, "sources": results}


@app.get("/analytics")
def analytics():
    """Summarise all logged questions."""
    return summarize_questions(all_questions())


@app.get("/questions/unanswered")
def unanswered():
    """List unanswered questions with how often each was asked."""
    return summarize_questions(all_questions())["top_unanswered"]

class SummaryIn(BaseModel):
    filename: str
    start_page: int = 1
    end_page: int = 10
    mode: str = "short"


@app.post("/summaries")
def create_summary(body: SummaryIn):
    """Summarise a page range of one document, citing the pages used."""
    if body.start_page < 1 or body.end_page < body.start_page:
        raise HTTPException(status_code=400, detail="Invalid page range.")
    if body.end_page - body.start_page + 1 > 40:
        raise HTTPException(status_code=400, detail="Choose 40 pages or fewer.")

    chunks = [
        c for c in load_chunks(body.filename)
        if body.start_page <= c["page_number"] <= body.end_page
    ]
    try:
        result = summarize(chunks, body.mode)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return {"filename": body.filename, **result}

TRACKED_URL = "http://127.0.0.1:8001/circular.html"


@app.post("/notices/check")
def run_notice_check():
    """Fetch the tracked page, compare it with the last check, and save this check."""
    try:
        return check_for_change(TRACKED_URL)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Could not check page: {exc}")


@app.get("/notices/status")
def notice_status():
    """Return the tracked URL and its most recent saved check."""
    return {"url": TRACKED_URL, "last_check": latest_check(TRACKED_URL)}