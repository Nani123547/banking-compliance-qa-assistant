"""Build sparse TF-IDF embeddings without a downloaded model or pickle."""
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from pypdf import PdfReader
from scipy.sparse import save_npz

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from compliance.config import INDEX, ROOT  # noqa: E402
from compliance.indexing import chunk_page, make_vectorizer  # noqa: E402


def main():
    sources = json.loads(
        (ROOT / "data/raw/manifest.json").read_text(encoding="utf-8")
    )
    chunks = []
    for source in sources:
        reader = PdfReader(ROOT / "data/raw" / f"{source['id']}.pdf")
        for page_no, page in enumerate(reader.pages, 1):
            text = page.extract_text()
            # CFR PDFs use two columns; plain extraction follows content order.
            # Remove running headers/print metadata and neighbouring sections.
            if source["id"] in ("cip", "sar"):
                text = "\n".join(text.splitlines()[2:]).split("VerDate")[0]
                section = "1020.220" if source["id"] == "cip" else "1020.320"
                if page_no == 1:
                    heading = "Customer" if source["id"] == "cip" else "Reports"
                    start = re.search(
                        r"(?m)^§\s*" + re.escape(section) + r"\s+" + heading, text
                    )
                    if not start:
                        raise ValueError("Section heading not found")
                    text = text[start.start():]
                next_section = re.search(
                    r"(?m)^§\s*1020\.(?!220\b|320\b)\d+\s", text
                )
                if next_section:
                    text = text[:next_section.start()]
            else:
                if page_no <= 4:
                    continue  # Cover, authority, foreword, table of contents.
                text = "\n".join(
                    line for line in text.splitlines()
                    if not re.fullmatch(r"FIPS Publication 199\s*", line)
                    and not line.startswith("Standards for Security Categorization")
                    and not re.fullmatch(r"[_\s\d]+", line)
                )
            for number, piece in enumerate(chunk_page(text)):
                chunks.append({
                    "id": f"{source['id']}-p{page_no}-{number}",
                    "source": source["id"], "title": source["title"],
                    "version": source["version"], "page": page_no,
                    "url": source["url"], "text": piece,
                })
    vectorizer = make_vectorizer()
    matrix = vectorizer.fit_transform([c["text"] for c in chunks])
    INDEX.mkdir(parents=True, exist_ok=True)
    save_npz(INDEX / "vectors.npz", matrix)
    np.save(INDEX / "idf.npy", vectorizer.idf_, allow_pickle=False)
    payload = {
        "built_at": datetime.now(timezone.utc).isoformat(),
        "representation": "word unigram/bigram sparse TF-IDF; 110 words, 25 overlap",
        "vocabulary": {k: int(v) for k, v in vectorizer.vocabulary_.items()},
        "sources": sources, "chunks": chunks,
    }
    (INDEX / "index.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Built {len(chunks)} chunks; {matrix.shape[1]} sparse features.")


if __name__ == "__main__":
    main()
