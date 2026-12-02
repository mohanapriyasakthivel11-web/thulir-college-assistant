# tests/test_api.py
from fastapi.testclient import TestClient

from app.api.main import app

client = TestClient(app)


def test_health_returns_ok():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_blank_question_is_rejected():
    response = client.post("/questions/ask", json={"question": "   "})
    assert response.status_code == 400


def test_missing_question_field_is_rejected():
    response = client.post("/questions/ask", json={})
    assert response.status_code == 422

def test_non_pdf_upload_is_rejected():
    response = client.post(
        "/documents/upload",
        files={"file": ("notes.txt", b"hello", "text/plain")},
    )
    assert response.status_code == 400    