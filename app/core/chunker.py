# app/core/chunker.py
# Splits page text into smaller chunks that keep their page numbers.


def clean_text(text):
    """Collapse runs of whitespace into single spaces."""
    return " ".join(text.split())


def chunk_words(words, chunk_size, overlap):
    """Split a list of words into chunks of chunk_size words, overlapping by overlap words."""
    if chunk_size <= overlap:
        raise ValueError("chunk_size must be greater than overlap")

    chunks = []
    step = chunk_size - overlap
    for start in range(0, len(words), step):
        piece = words[start:start + chunk_size]
        if piece:
            chunks.append(" ".join(piece))
        if start + chunk_size >= len(words):
            break
    return chunks


def chunk_pages(pages, chunk_size=80, overlap=15):
    """Turn a list of pages into a list of chunks, each with its page number."""
    all_chunks = []
    for page in pages:
        text = clean_text(page["text"])
        if not text:
            continue
        words = text.split(" ")
        for piece in chunk_words(words, chunk_size, overlap):
            all_chunks.append({"page_number": page["page_number"], "text": piece})
    return all_chunks# app/core/chunker.py
# Splits page text into smaller chunks that keep their page numbers.


def clean_text(text):
    """Collapse runs of whitespace into single spaces."""
    return " ".join(text.split())


def chunk_words(words, chunk_size, overlap):
    """Split a list of words into chunks of chunk_size words, overlapping by overlap words."""
    if chunk_size <= overlap:
        raise ValueError("chunk_size must be greater than overlap")

    chunks = []
    step = chunk_size - overlap
    for start in range(0, len(words), step):
        piece = words[start:start + chunk_size]
        if piece:
            chunks.append(" ".join(piece))
        if start + chunk_size >= len(words):
            break
    return chunks


def chunk_pages(pages, chunk_size=80, overlap=15):
    """Turn a list of pages into a list of chunks, each with its page number."""
    all_chunks = []
    for page in pages:
        text = clean_text(page["text"])
        if not text:
            continue
        words = text.split(" ")
        for piece in chunk_words(words, chunk_size, overlap):
            all_chunks.append({"page_number": page["page_number"], "text": piece})
    return all_chunks