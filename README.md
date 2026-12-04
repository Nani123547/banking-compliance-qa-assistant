# Banking Compliance Q&A Assistant

Evidence-first RAG assistant for public US banking and security reference documents. It retrieves supporting passages, cites sources, and refuses when evidence is weak.

**Demo:** [Live demo link](https://banking-compliance-app-assistant-koteswararaokanaparthi.streamlit.app).

> Informational only. Not legal or compliance advice. Always check the official source documents.

## What it does

- Searches a small, versioned library: US customer identification and suspicious activity regulations, plus NIST FIPS 199
- Shows document title, edition, PDF page, official link, and supporting passage
- Refuses with **“Not found in the documents.”** when the relevance gate fails (before calling Groq)
- Uses Groq only to select verbatim quotations from retrieved passages
- Works without an API key in **retrieval-only mode**
- Ships a prebuilt sparse index (~sub-MB); no model or PDF download at startup

**Scope note:** Regulations use the July 1, 2024 CFR edition; FIPS 199 is February 2004. Educational snapshots only. PCI DSS, Basel, and GDPR are not included.

## Tech stack

Python 3.12 · Streamlit · scikit-learn TF-IDF · SciPy/NumPy · pypdf · requests · Groq API

`Question → top-5 retrieval → relevance gate → optional Groq quote selection → exact quotation validation → cited evidence`

## Run locally

1. Install **Python 3.12**.
2. Create a virtual environment and install dependencies:

```bash
python -m venv .venv
# Windows
.\.venv\Scripts\python -m pip install -r requirements.txt
# macOS/Linux
.venv/bin/python -m pip install -r requirements.txt
```

3. Start the app:

```bash
# Windows
.\.venv\Scripts\python -m streamlit run app.py
# macOS/Linux
.venv/bin/python -m streamlit run app.py
```

Open http://localhost:8501. Stop with Ctrl+C.

### API key (optional)

Without a key, the app still retrieves and shows source passages.

1. Get a free key at https://console.groq.com/keys
2. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and set:

```toml
GROQ_API_KEY = "your_key_here"
```

Or set the environment variable `GROQ_API_KEY`. The app reads Streamlit secrets first, then the environment. Never commit `.streamlit/secrets.toml` or `.env`.

Optional: set `GROQ_MODEL` (default `openai/gpt-oss-20b`).

### Rebuild, test, and measure (optional)

```bash
python scripts/download_data.py   # PDFs → data/raw/ (gitignored)
python scripts/build_index.py     # rebuild data/index/
python -m pytest -q
python eval/run_eval.py
```

Use `requirements-dev.txt` for pytest and ruff.

## Deploy on Streamlit Community Cloud

1. Push this repo to GitHub.
2. Create an app at https://share.streamlit.io pointing at `app.py` on branch `main`.
3. Set Python to **3.12**.
4. In **Secrets**, add:

```toml
GROQ_API_KEY = "your_key_here"
```

## Project structure

- `app.py` — Streamlit UI
- `compliance/` — config, retrieval, citation, Groq evidence selection
- `data/sources.json`, `data/index/` — source manifest and prebuilt sparse index
- `scripts/` — PDF download and index build
- `eval/` — labeled questions and measured results
- `tests/` — unit and app tests

## Licence and data

Application code: MIT. Source documents retain their own terms. See [DATA_SOURCES.md](DATA_SOURCES.md).
