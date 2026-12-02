# app/core/summarize.py
# Builds a page-cited summary of selected study pages.

import os

from dotenv import load_dotenv
from google import genai

NOT_FOUND_MESSAGE = "No text was found for the selected pages."
MAX_CHARS = 12000
MODES = {"short", "detailed"}

load_dotenv()


def build_summary_prompt(chunks, mode):
    """Join page-labelled passages into one prompt, stopping before MAX_CHARS. Returns (prompt, pages_used)."""
    ordered = sorted(chunks, key=lambda c: c["page_number"])
    lines, pages_used, total = [], set(), 0

    for chunk in ordered:
        line = f"(page {chunk['page_number']}) {chunk['text']}"
        if total + len(line) > MAX_CHARS:
            break
        lines.append(line)
        pages_used.add(chunk["page_number"])
        total += len(line)

    if mode == "short":
        style = "Give exactly 5 short bullet points."
    else:
        style = "Group the points under short topic headings, with 2 to 4 sentences per topic."

    prompt = (
        "You summarise study material for a college student.\n"
        "Rules:\n"
        "1. Use ONLY the passages below. Do not add outside knowledge.\n"
        "2. End each point with the page it came from, like (page 26).\n"
        f"3. {style}\n\n"
        "Passages:\n" + "\n".join(lines) + "\n\nSummary:"
    )
    return prompt, sorted(pages_used)


def summarize(chunks, mode="short"):
    """Return a page-cited summary plus the pages it was based on."""
    if mode not in MODES:
        raise ValueError(f"mode must be one of {sorted(MODES)}")
    if not chunks:
        return {"summary": NOT_FOUND_MESSAGE, "found": False, "pages_used": []}

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set. Add it to your .env file.")

    prompt, pages_used = build_summary_prompt(chunks, mode)
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
    )
    return {"summary": response.text.strip(), "found": True, "pages_used": pages_used}