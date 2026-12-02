# app/services/analytics.py
# Summarises logged questions with Pandas.

import pandas as pd


def summarize_questions(rows):
    """Return the total, the share answered from documents, and the most-asked unanswered questions."""
    if not rows:
        return {"total": 0, "found_rate": 0.0, "top_unanswered": []}

    df = pd.DataFrame(rows)
    unanswered = df.loc[~df["found"], "question"]
    top = unanswered.value_counts().head(5)

    return {
        "total": len(df),
        "found_rate": round(float(df["found"].mean()), 2),
        "top_unanswered": [
            {"question": question, "times": int(count)} for question, count in top.items()
        ],
    }