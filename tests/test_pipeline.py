import json
from unittest.mock import Mock

import pytest
import requests

from compliance.answering import answer, select_quotes
from compliance.config import MIN_COVERAGE, REFUSAL, THRESHOLD
from compliance.indexing import chunk_page, normalize
from compliance.retrieval import Hit, Retriever, citation, supported


@pytest.fixture(scope="module")
def retriever():
    return Retriever()


def test_normalization():
    assert normalize("iden-\ntity \n check") == "identity check"


def test_chunk_overlap_and_coverage():
    text = " ".join(str(i) for i in range(400))
    chunks = chunk_page(text)
    assert all(len(c.split()) <= 110 for c in chunks)
    assert chunks[0].split()[-25:] == chunks[1].split()[:25]
    assert set(text.split()) == set(" ".join(chunks).split())
    assert chunk_page("") == []


@pytest.mark.parametrize("size,overlap", [(0, 0), (4, 4), (4, -1)])
def test_bad_chunk_settings(size, overlap):
    with pytest.raises(ValueError):
        chunk_page("words", size, overlap)


def test_retrieval_and_citation(retriever):
    hits = retriever.search("How does FIPS 199 define confidentiality?")
    assert hits[0].chunk["source"] == "fips199"
    assert "unauthorized disclosure" in " ".join(h.chunk["text"] for h in hits)
    formatted = citation(hits[0].chunk)
    assert "NIST FIPS 199" in formatted
    assert f"PDF page {hits[0].chunk['page']}" in formatted
    assert "#page=" in formatted


def test_threshold_boundaries():
    assert not supported([])
    assert supported([Hit({}, THRESHOLD, MIN_COVERAGE)])
    assert not supported([Hit({}, THRESHOLD - 0.001, 1)])
    assert not supported([Hit({}, 1, MIN_COVERAGE - 0.001)])


def test_refusal_offline_skips_llm(retriever):
    selector = Mock(side_effect=AssertionError("Must not call generation"))
    general = Mock(side_effect=AssertionError("Must not call general answer"))
    result = answer(
        "What is the recipe for chocolate cake?", retriever, key="",
        selector=selector, general=general,
    )
    assert result["mode"] == "refusal"
    assert result["message"] == REFUSAL
    assert result["hits"] == []
    assert not result.get("general_answer")
    selector.assert_not_called()
    general.assert_not_called()


def test_out_of_scope_general_answer(retriever):
    selector = Mock(side_effect=AssertionError("Must not call quote selection"))
    general = Mock(return_value=(
        "This is outside the banking compliance library.\n\nHere is a clear general answer about cake.",
        None,
    ))
    result = answer(
        "What is the recipe for chocolate cake?", retriever, key="test",
        selector=selector, general=general,
    )
    assert result["mode"] == "out_of_scope"
    assert result["message"] == REFUSAL
    assert "outside" in result["general_answer"].lower() or "cake" in result["general_answer"].lower()
    assert "out of scope" in result["general_note"].lower() or "outside" in result["general_note"].lower()
    selector.assert_not_called()
    general.assert_called_once()


def test_missing_key_retrieval_only(retriever):
    result = answer("How does FIPS 199 define confidentiality?", retriever, key="")
    assert result["mode"] == "retrieval"
    assert result["hits"] and not result["quotes"]


@pytest.mark.parametrize("question", ["", "short", "x" * 601, None])
def test_input_validation(question, retriever):
    with pytest.raises(ValueError):
        answer(question, retriever, key="")


def response_for(data):
    response = Mock(status_code=200, headers={})
    response.json.return_value = {"choices": [{"message": {"content": json.dumps(data)}}]}
    return response


def test_grounded_quote_validation(retriever):
    hits = retriever.search("How does FIPS 199 define confidentiality?")
    chunk = hits[0].chunk
    data = {"quotes": [{"id": chunk["id"], "quote": chunk["text"][:100]}]}
    quotes, error = select_quotes("question", hits, "test", "test", post=Mock(return_value=response_for(data)))
    assert not error and quotes[0]["quote"] in chunk["text"]


@pytest.mark.parametrize("data", [
    {"quotes": [{"id": "fabricated", "quote": "This is a fabricated compliance requirement."}]},
    {"quotes": [{"id": "real", "quote": "This is invented and not from a source passage."}]},
    {"quotes": "bad shape"},
])
def test_rejects_invented_evidence(data, retriever):
    hits = retriever.search("What is confidentiality?")
    if isinstance(data["quotes"], list) and data["quotes"][0]["id"] == "real":
        data["quotes"][0]["id"] = hits[0].chunk["id"]
    quotes, error = select_quotes("question", hits, "test", "test", post=Mock(return_value=response_for(data)))
    assert quotes is None and error


def test_rate_limit_retries(retriever):
    response = Mock(status_code=429, headers={"retry-after": "1"})
    response.raise_for_status.side_effect = requests.HTTPError()
    post, sleep = Mock(return_value=response), Mock()
    quotes, error = select_quotes(
        "question", retriever.search("confidentiality"), "test", "test",
        post=post, sleep=sleep,
    )
    assert post.call_count == 3 and sleep.call_count == 2
    assert quotes is None and error


def test_network_fallback(retriever):
    post = Mock(side_effect=requests.ConnectionError())
    quotes, error = select_quotes(
        "question", retriever.search("confidentiality"), "test", "test",
        post=post, sleep=Mock(),
    )
    assert post.call_count == 3 and error and quotes is None


def test_generation_fallback_and_abstention(retriever):
    q = "How does FIPS 199 define confidentiality?"
    result = answer(q, retriever, key="test", selector=lambda *a: (None, "Unavailable"))
    assert result["mode"] == "retrieval"
    result = answer(q, retriever, key="test", selector=lambda *a: ([], None))
    assert result["mode"] == "refusal"


def test_chunk_page_metadata(retriever):
    for chunk in retriever.chunks:
        assert chunk["page"] >= 1
        assert chunk["title"] and chunk["url"].startswith("https://")
        assert len(chunk["text"].split()) <= 170
