# app/core/search.py
# Ranks text chunks by how many meaningful question words they contain.

import math
import re
from collections import Counter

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


def build_word_weights(chunks):
    """Return a rarity weight for each word. Every weight is above zero, so small documents still match."""
    total = len(chunks)
    doc_freq = Counter()
    for chunk in chunks:
        doc_freq.update(set(tokenize(chunk["text"])))
    return {word: math.log((1 + total) / (1 + df)) + 1 for word, df in doc_freq.items()}


def weighted_search(question, chunks, top_k=3, min_score=0.0):
    """Rank chunks by the rarity weights of matching question words, one result per page."""
    weights = build_word_weights(chunks)
    question_words = set(tokenize(question))
    if not question_words or not chunks:
        return []

    scored = []
    for chunk in chunks:
        chunk_words = set(tokenize(chunk["text"]))
        score = sum(weights.get(w, 0) for w in question_words if w in chunk_words)
        scored.append((score, chunk))

    scored.sort(key=lambda item: item[0], reverse=True)

    results, seen_pages = [], set()
    for score, chunk in scored:
        if score <= min_score or chunk["page_number"] in seen_pages:
            continue
        seen_pages.add(chunk["page_number"])
        results.append({**chunk, "score": round(score, 2)})
        if len(results) == top_k:
            break
    return results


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