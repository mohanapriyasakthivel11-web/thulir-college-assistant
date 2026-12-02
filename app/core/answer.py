# app/core/answer.py
# Builds a grounded prompt from retrieved chunks and asks the AI model for an answer.

import os
import re

from dotenv import load_dotenv
from google import genai

NOT_FOUND_MESSAGE = "This information was not found in the uploaded documents."

load_dotenv()


def build_prompt(question, results):
    """Combine the question and retrieved chunks into one instruction for the model."""
    sources = []
    for index, item in enumerate(results, start=1):
        sources.append(f"[{index}] (page {item['page_number']}) {item['text']}")
    source_text = "\n".join(sources)

    return (
        "You answer questions about college documents.\n"
        "Rules:\n"
        "1. Use ONLY the sources below. Do not use outside knowledge.\n"
        "2. If the sources clearly answer the question, give a short answer and cite the source, like [1].\n"
        "3. If the sources do not clearly answer the question, reply with exactly this sentence and nothing else: "
        f"{NOT_FOUND_MESSAGE}\n\n"
        f"Sources:\n{source_text}\n\n"
        f"Question: {question}\n"
        "Answer:"
    )


def answer_question(question, results):
    """Return an answer grounded in results, or the not-found message if there are none."""
    if not results:
        return NOT_FOUND_MESSAGE

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set. Add it to your .env file.")

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=build_prompt(question, results),
    )
    return response.text.strip()

CITATION_PATTERN = re.compile(r"\[(\d+)\]")


def build_response(question, results):
    """Return a structured answer: found flag, answer text, and citations mapped to pages."""
    not_found = {"answer": NOT_FOUND_MESSAGE, "found": False, "citations": []}
    if not results:
        return not_found

    raw = answer_question(question, results)
    if raw.strip() == NOT_FOUND_MESSAGE:
        return not_found

    cited = sorted({int(n) for n in CITATION_PATTERN.findall(raw)})
    citations = [
        {
            "source_number": n,
            "filename": results[n - 1].get("filename"),
            "page_number": results[n - 1]["page_number"],
        }
        for n in cited
        if 1 <= n <= len(results)
    ]

    # An answer with no valid citation can't be checked, so don't trust it.
    if not citations:
        return not_found

    return {"answer": raw, "found": True, "citations": citations}