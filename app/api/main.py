# app/api/main.py
# HTTP endpoints for the college assistant.

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.core.answer import answer_question
from app.core.search import weighted_search
from app.services.query import list_documents, load_chunks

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


@app.post("/questions/ask")
def ask(body: QuestionIn):
    """Search the stored chunks and return a grounded answer with its sources."""
    if not body.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    chunks = load_chunks(body.filename)
    results = weighted_search(body.question, chunks, top_k=body.top_k)
    answer = answer_question(body.question, results)
    return {"question": body.question, "answer": answer, "sources": results}