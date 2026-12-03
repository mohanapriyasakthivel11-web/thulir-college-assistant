# app/core/semantic.py
# Embedding search: ranks chunks by cosine similarity to the question.

from functools import lru_cache

import numpy as np
from sentence_transformers import SentenceTransformer

MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"


@lru_cache(maxsize=1)
def load_model():
    """Load the embedding model once. The first call downloads it; later calls reuse it."""
    return SentenceTransformer(MODEL_NAME)


def embed_chunks(chunks):
    """Return one normalised vector per chunk, in the same order as the chunks."""
    if not chunks:
        return np.zeros((0, 0))
    texts = [chunk["text"] for chunk in chunks]
    return load_model().encode(texts, normalize_embeddings=True, convert_to_numpy=True)


def semantic_search(question, chunks, embeddings, top_k=3, min_score=0.3):
    """Rank chunks by cosine similarity to the question, one result per page, best first."""
    if not chunks or not question.strip():
        return []

    question_vector = load_model().encode(
        question, normalize_embeddings=True, convert_to_numpy=True
    )
    scores = embeddings @ question_vector
    order = np.argsort(-scores)

    results, seen_pages = [], set()
    for index in order:
        chunk = chunks[index]
        score = float(scores[index])
        if score < min_score or chunk["page_number"] in seen_pages:
            continue
        seen_pages.add(chunk["page_number"])
        results.append({**chunk, "score": round(score, 3)})
        if len(results) == top_k:
            break
    return results