# app/core/evaluate.py
# Measures whether the search finds a chunk from the expected page.

import pandas as pd

from app.core.chunker import chunk_pages
from app.core.pdf_reader import extract_pages
from app.core.search import weighted_search


def evaluate_retrieval(pdf_path, questions_csv, chunk_size=80, overlap=15, top_k=3):
    """Return a DataFrame showing whether the expected page appears in the top results."""
    pages = extract_pages(pdf_path)
    chunks = chunk_pages(pages, chunk_size, overlap)
    questions = pd.read_csv(questions_csv)

    rows = []
    for _, row in questions.iterrows():
        results = weighted_search(row["question"], chunks, top_k=top_k)
        found_pages = [r["page_number"] for r in results]
        rows.append({
            "question": row["question"],
            "expected_page": int(row["expected_page"]),
            "found_pages": found_pages,
            "hit": int(row["expected_page"]) in found_pages,
        })
    return pd.DataFrame(rows)


if __name__ == "__main__":
    table = evaluate_retrieval(
        "data/sample_docs/nptel_book.pdf",
        "data/eval_questions.csv",
    )
    print(table.to_string())
    print(f"\nHit rate: {table['hit'].mean():.0%}")