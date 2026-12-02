# app/core/search.py
# Ranks text chunks by how many meaningful question words they contain.

import re

import numpy as np
import pandas as pd

STOP_WORDS = {
    "is", "the", "a", "an", "what", "when", "where", "how", "do", "does",
    "of", "to", "in", "on", "for", "and", "be", "it", "can", "i",
}


def tokenize(text):
    """Return the lowercase words in text, without punctuation or stop words."""
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [word for word in words if word not in STOP_WORDS]


def score_chunk(question_words, chunk_text):
    """Count how many distinct question words appear in the chunk."""
    chunk_words = set(tokenize(chunk_text))
    return sum(1 for word in set(question_words) if word in chunk_words)


def search_chunks(question, chunks, top_k=3, min_score=1):
    """Return up to top_k chunks with at least min_score matches, best first."""
    question_words = tokenize(question)
    if not question_words or not chunks:
        return []

    scores = np.array([score_chunk(question_words, c["text"]) for c in chunks])
    order = np.argsort(-scores, kind="stable")

    results = []
    for index in order[:top_k]:
        if scores[index] < min_score:
            break
        results.append({**chunks[index], "score": int(scores[index])})
    return results


def results_table(results):
    """Turn search results into a Pandas table, for display or analysis."""
    return pd.DataFrame(results, columns=["page_number", "score", "text"])