import re

from sklearn.feature_extraction.text import TfidfVectorizer


def normalize(text):
    # Join line-break hyphenation only; keep a normalized, auditable excerpt.
    text = re.sub(r"(\w)[-\u00ad]\s*\n\s*(\w)", r"\1\2", text)
    return re.sub(r"\s+", " ", text).strip()


def chunk_page(text, size=110, overlap=25):
    if size <= 0 or overlap < 0 or overlap >= size:
        raise ValueError("Require size > overlap >= 0.")
    words = normalize(text).split()
    chunks = []
    for start in range(0, len(words), size - overlap):
        piece = words[start:start + size]
        if piece:
            chunks.append(" ".join(piece))
        if start + size >= len(words):
            break
    return chunks


def make_vectorizer(vocabulary=None):
    return TfidfVectorizer(
        lowercase=True, stop_words="english", ngram_range=(1, 2),
        sublinear_tf=True, norm="l2", vocabulary=vocabulary,
        token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z0-9]+\b",
    )
