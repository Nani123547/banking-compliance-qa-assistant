import json
import re
from dataclasses import dataclass

import numpy as np
from scipy.sparse import load_npz
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

from compliance.config import INDEX, MIN_COVERAGE, THRESHOLD
from compliance.indexing import make_vectorizer

QUESTION_WORDS = {
    "does", "according", "say", "says", "mean", "means", "define", "defined",
    "explain", "require", "required", "requirements", "document", "documents",
}


@dataclass(frozen=True)
class Hit:
    chunk: dict
    score: float
    coverage: float


def content_terms(text):
    text = re.sub(r"\bfips\s*199\b", "", text, flags=re.IGNORECASE)
    return set(re.findall(r"\b[a-z][a-z0-9]+\b", text.lower())) - (
        set(ENGLISH_STOP_WORDS) | QUESTION_WORDS
    )


class Retriever:
    def __init__(self, directory=INDEX):
        payload = json.loads((directory / "index.json").read_text(encoding="utf-8"))
        self.chunks = payload["chunks"]
        self.vectorizer = make_vectorizer(payload["vocabulary"])
        self.vectorizer.idf_ = np.load(directory / "idf.npy", allow_pickle=False)
        self.matrix = load_npz(directory / "vectors.npz")
        if self.matrix.shape[0] != len(self.chunks):
            raise ValueError("Index metadata and vectors differ. Rebuild the index.")

    def search(self, question, k=5):
        query = re.sub(r"\bfips\s*199\b", "", question, flags=re.IGNORECASE)
        vector = self.vectorizer.transform([query])
        scores = (self.matrix @ vector.T).toarray().ravel()
        terms = content_terms(question)
        # Definition headings in the source are useful evidence, not learned labels.
        # Boost only exact query terms under an uppercase definition/impact heading.
        if re.search(r"\b(define|mean|means|what is|what are)\b", query, re.IGNORECASE):
            for i, chunk in enumerate(self.chunks):
                headings = re.findall(r"\b([A-Z]{3,})\s+(?:[“\"]|if[—-])", chunk["text"])
                if terms & {heading.lower() for heading in headings}:
                    scores[i] += 0.15
        hits = []
        for index in np.argsort(-scores, kind="stable")[:k]:
            chunk = self.chunks[int(index)]
            coverage = len(terms & content_terms(chunk["text"])) / max(1, len(terms))
            hits.append(Hit(chunk, float(scores[index]), coverage))
        return hits


def supported(hits):
    # A heuristic abstention gate, not a calibrated probability of truth.
    return bool(
        hits and hits[0].score >= THRESHOLD
        and hits[0].coverage >= MIN_COVERAGE
    )


def citation(chunk):
    return (
        f"{chunk['title']} ({chunk['version']}), PDF page {chunk['page']} "
        f"— {chunk['url']}#page={chunk['page']}"
    )
