# Thulir College Assistant

Thulir helps students find college information from official documents. Each answer points to the document and page it came from. If the documents don't contain the answer, the assistant says so instead of guessing.

## Status

Early setup. The project structure and environment are in place. Document reading and question answering are not built yet.

## Setup

1. Create a virtual environment:
   `py -m venv .venv`
2. Activate it:
   `.\.venv\Scripts\Activate.ps1`
3. Install the dependencies (once `requirements.txt` has entries):
   `pip install -r requirements.txt`

   ## Retrieval evaluation

Evaluated on 6 questions against *The Joy of Computing using Python* (NPTEL, IIT Ropar), with the expected page verified by reading each page.

| Stage | Chunk size / overlap | Hit rate |
|---|---|---|
| Day 5 baseline (keyword search) | 80 / 15 | 4 of 6 (67%) |
| Day 5 baseline (keyword search) | 40 / 10 | 2 of 6 (33%) |
| Day 6 (rarity weighting) | 80 / 15 | 5 of 6 (83%) |
| Day 6 (rarity weighting) | 40 / 10 | 3 of 6 (50%) |

The evaluation uses *The Joy of Computing using Python* (NPTEL, IIT Ropar). The PDF is not stored in this repository. Download it from the source listed in `data/sample_docs/SOURCES.md` and place it at `data/sample_docs/nptel_book.pdf`.
## known linitations
- Answers can be "not found" when the explanation is split across chunk boundaries, because the assistant refuses rather than guesses.