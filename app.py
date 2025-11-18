import os

import streamlit as st

from compliance.answering import answer
from compliance.config import DEFAULT_MODEL, DISCLAIMER
from compliance.retrieval import Retriever

st.set_page_config(page_title="Banking Compliance Q&A", page_icon="🏦", layout="centered")
st.title("Banking Compliance Q&A")
st.write("Find the passage. Check the source. Know when the answer is missing.")
st.warning(DISCLAIMER)
st.caption(
    "Historical reference library: US bank customer identification and suspicious "
    "activity reporting (2024 edition), plus NIST FIPS 199 (2004). "
    "Not a complete or current statement of banking law. Do not enter customer data."
)


@st.cache_resource(show_spinner="Loading the small local evidence index…")
def load_retriever():
    return Retriever()


def setting(name, default=""):
    try:
        value = st.secrets[name]
        if value:
            return value
    except (FileNotFoundError, KeyError, st.errors.StreamlitSecretNotFoundError):
        pass
    return os.getenv(name, default)


def show_source(chunk, text):
    st.markdown(f"**{chunk['title']}** · {chunk['version']} · PDF page {chunk['page']}")
    st.link_button("Open official source", f"{chunk['url']}#page={chunk['page']}")
    st.write(text)


with st.sidebar:
    st.subheader("Evidence, not guesswork")
    st.write("Built by Koteswararao Kanaparthi")
    st.caption("Software Engineer · ML, data and cloud systems")
    retrieval_only = st.toggle("Keep everything offline", value=False)
    st.caption("Offline mode never calls Groq. Official source links still need internet.")
    st.write("Scope: US reference documents only.")

examples = [
    "How does FIPS 199 define confidentiality?",
    "When must a bank file a suspicious activity report?",
    "What is the recipe for chocolate cake?",
]
example = st.selectbox("Try an example", ["Write my own question", *examples])
with st.form("question_form"):
    question = st.text_area(
        "Your question", value="" if example == "Write my own question" else example,
        max_chars=600, placeholder="Ask about a requirement in the reference library…",
    )
    submitted = st.form_submit_button("Find supporting evidence", type="primary")

if submitted:
    try:
        with st.spinner("Searching passages and checking the evidence…"):
            result = answer(
                question, load_retriever(),
                key="" if retrieval_only else setting("GROQ_API_KEY"),
                model=setting("GROQ_MODEL", DEFAULT_MODEL),
            )
        if result["mode"] == "refusal":
            st.info(result["message"])
            st.caption("Try a narrower question covered by this small reference library.")
        else:
            st.subheader(result["message"])
            for item in result["quotes"]:
                show_source(item["chunk"], item["quote"])
            if result["mode"] == "retrieval":
                for hit in result["hits"][:3]:
                    show_source(hit.chunk, hit.chunk["text"])
            with st.expander("View source passages"):
                for hit in result["hits"]:
                    st.caption(
                        f"Similarity {hit.score:.3f} · keyword coverage {hit.coverage:.0%} "
                        "(heuristics, not truth probabilities)"
                    )
                    show_source(hit.chunk, hit.chunk["text"])
        st.caption(
            "How this answer was found: sparse word-vector search → relevance gate "
            "→ optional Groq evidence selection → exact quote and source validation. "
            "Citations use PDF page numbers, not printed page labels."
        )
    except ValueError as exc:
        st.error(str(exc))
    except (OSError, KeyError):
        st.error("The local index could not load. Run the download and build scripts, then restart.")
