import os

import streamlit as st

from compliance.answering import answer
from compliance.config import DEFAULT_MODEL, DISCLAIMER
from compliance.retrieval import Retriever

st.set_page_config(page_title="Banking Compliance Q&A", page_icon="🏦", layout="centered")

if "welcome_seen" not in st.session_state:
    st.session_state.welcome_seen = False


@st.dialog("About this project")
def welcome_dialog():
    st.markdown(
        "### Banking Compliance Q&A Assistant\n"
        "I built this as an **evidence-first** demo: it searches a small, versioned "
        "library of public US banking and security documents, cites the supporting "
        "passage, and refuses when retrieval is weak.\n\n"
        "**What you can do**\n"
        "- Ask about customer identification (CIP), suspicious activity reporting (SAR), "
        "or NIST FIPS 199 definitions.\n"
        "- In-scope answers show **verbatim quotes** from the local index (Groq only "
        "picks quotations; it does not invent legal text).\n"
        "- Out-of-scope questions still show **Not found in the documents**, plus an "
        "optional **general Groq answer** clearly labeled as outside this library.\n"
        "- Use **Keep everything offline** to skip Groq entirely.\n\n"
        "**Stack:** Streamlit · sparse TF-IDF retrieval · Groq · prebuilt local index.\n\n"
        f"*{DISCLAIMER}*"
    )
    st.caption("Built by Koteswararao Kanaparthi — Software Engineer, ML, data and cloud systems")
    if st.button("Got it — continue", type="primary", use_container_width=True):
        st.session_state.welcome_seen = True
        st.rerun()


if not st.session_state.welcome_seen:
    welcome_dialog()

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


def _escape(text):
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def panel(kind, title, body="", footnote=""):
    """Colored result panels. kind: groq | local | status."""
    styles = {
        "groq": {
            "bg": "#F3E8FF", "border": "#7C3AED", "title": "#5B21B6", "badge": "Groq",
        },
        "local": {
            "bg": "#E6F4F1", "border": "#007F73", "title": "#0F5C54", "badge": "Local index",
        },
        "status": {
            "bg": "#E8EEF5", "border": "#3B6EA5", "title": "#1E3A5F", "badge": "Library check",
        },
    }
    s = styles.get(kind, styles["status"])
    footnote_html = (
        f"<div style='margin-top:0.65rem;font-size:0.85rem;opacity:0.85;'>{_escape(footnote)}</div>"
        if footnote else ""
    )
    body_html = (
        f"<div style='margin-top:0.55rem;white-space:pre-wrap;line-height:1.45;'>{_escape(body)}</div>"
        if body else ""
    )
    st.markdown(
        f"""
<div style="background:{s['bg']};border-left:6px solid {s['border']};border-radius:10px;
            padding:0.9rem 1rem;margin:0.6rem 0 1rem 0;color:#162D3A;">
  <div style="display:flex;align-items:center;gap:0.5rem;flex-wrap:wrap;">
    <span style="background:{s['border']};color:white;font-size:0.72rem;font-weight:700;
                 letter-spacing:0.04em;text-transform:uppercase;padding:0.15rem 0.5rem;border-radius:999px;">
      {s['badge']}
    </span>
    <span style="color:{s['title']};font-weight:700;font-size:1.05rem;">{_escape(title)}</span>
  </div>
  {body_html}{footnote_html}
</div>
""",
        unsafe_allow_html=True,
    )


with st.sidebar:
    st.subheader("Evidence, not guesswork")
    st.write("Built by Koteswararao Kanaparthi")
    st.caption("Software Engineer · ML, data and cloud systems")
    retrieval_only = st.toggle("Keep everything offline", value=False)
    st.caption("Offline mode never calls Groq. Official source links still need internet.")
    st.write("Scope: US reference documents only.")
    if st.button("About this project"):
        st.session_state.welcome_seen = False
        st.rerun()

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
        st.caption(
            "Color guide: **purple = Groq-selected quotes or general answers** · **teal = local document index** · "
            "**blue = library status** (not a model answer)."
        )
        if result["mode"] in {"refusal", "out_of_scope"}:
            panel(
                "status",
                result["message"],
                "No matching passage passed the relevance gate in this small reference library.",
                "Try a narrower question about CIP, SAR, or FIPS 199.",
            )
            if result.get("general_answer"):
                note = result.get("general_note") or (
                    "This question is outside the local reference library. "
                    "The text below is a general Groq answer, not document evidence."
                )
                panel(
                    "groq",
                    "General answer (out of scope)",
                    f"{note}\n\n{result['general_answer']}",
                    "Not legal advice. Not grounded in the app index. Verify important facts from official sources.",
                )
            elif result.get("general_error"):
                panel("status", "General Groq answer unavailable", result["general_error"])
        elif result["mode"] == "evidence":
            panel(
                "groq",
                result["message"],
                "Groq selected verbatim quotations from retrieved passages. Quotes are validated against the local index before display.",
            )
            for item in result["quotes"]:
                with st.container(border=True):
                    st.markdown(
                        '<span style="background:#7C3AED;color:white;font-size:0.72rem;'
                        'font-weight:700;padding:0.12rem 0.45rem;border-radius:999px;">'
                        "Groq-selected document quote</span>",
                        unsafe_allow_html=True,
                    )
                    show_source(item["chunk"], item["quote"])
            with st.expander("View source passages (local index)"):
                for hit in result["hits"]:
                    st.caption(
                        f"Similarity {hit.score:.3f} · keyword coverage {hit.coverage:.0%} "
                        "(heuristics, not truth probabilities)"
                    )
                    show_source(hit.chunk, hit.chunk["text"])
        else:
            panel(
                "local",
                result["message"],
                "Showing passages from the local sparse index only. No Groq generation was used for this result.",
            )
            for hit in result["hits"][:3]:
                with st.container(border=True):
                    st.markdown(
                        '<span style="background:#007F73;color:white;font-size:0.72rem;'
                        'font-weight:700;padding:0.12rem 0.45rem;border-radius:999px;">'
                        "Local passage</span>",
                        unsafe_allow_html=True,
                    )
                    show_source(hit.chunk, hit.chunk["text"])
            with st.expander("View source passages (local index)"):
                for hit in result["hits"]:
                    st.caption(
                        f"Similarity {hit.score:.3f} · keyword coverage {hit.coverage:.0%} "
                        "(heuristics, not truth probabilities)"
                    )
                    show_source(hit.chunk, hit.chunk["text"])
        st.caption(
            "How this answer was found: sparse word-vector search → relevance gate "
            "→ optional Groq evidence selection or out-of-scope general answer "
            "→ exact quote and source validation when in scope. "
            "Citations use PDF page numbers, not printed page labels."
        )
    except ValueError as exc:
        st.error(str(exc))
    except (OSError, KeyError):
        st.error("The local index could not load. Run the download and build scripts, then restart.")
