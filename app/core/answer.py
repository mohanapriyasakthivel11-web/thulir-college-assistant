# app/core/answer.py
# Builds a grounded prompt from retrieved chunks and asks the AI model for an answer.

import os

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
        "Use ONLY the sources below. If the sources do not contain the answer, "
        f"reply exactly: {NOT_FOUND_MESSAGE}\n"
        "Cite the source number you used, like [1].\n\n"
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