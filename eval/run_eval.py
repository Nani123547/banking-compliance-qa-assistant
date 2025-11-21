"""Offline retrieval/refusal benchmark. Never calls Groq."""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from compliance.config import MIN_COVERAGE, ROOT, THRESHOLD  # noqa: E402
from compliance.retrieval import Retriever, supported  # noqa: E402


def evaluate():
    cases = json.loads((ROOT / "eval/questions.json").read_text(encoding="utf-8"))
    retriever = Retriever()
    rows = []
    for case in cases:
        hits = retriever.search(case["question"])
        accepted = supported(hits)

        def matches(hit):
            return (
                hit.chunk["source"] == case.get("source")
                and case.get("evidence", "").lower() in hit.chunk["text"].lower()
            )

        top1 = matches(hits[0]) if not case.get("refuse") else False
        top5 = any(matches(h) for h in hits) if not case.get("refuse") else False
        passed = not accepted if case.get("refuse") else accepted and top5
        rows.append({
            **case, "accepted": accepted, "top1": top1, "top5": top5,
            "passed": passed, "score": hits[0].score, "coverage": hits[0].coverage,
            "retrieved_ids": [h.chunk["id"] for h in hits],
        })
    positives = [r for r in rows if not r.get("refuse")]
    negatives = [r for r in rows if r.get("refuse")]
    return {
        "evaluated_at": datetime.now(timezone.utc).isoformat(),
        "scope": "Offline, author-written development benchmark. No LLM answer-quality measurement.",
        "threshold": THRESHOLD, "minimum_coverage": MIN_COVERAGE,
        "total": len(rows), "in_scope": len(positives), "out_of_scope": len(negatives),
        "top1_hits": sum(r["top1"] for r in positives),
        "top5_hits": sum(r["top5"] for r in positives),
        "correct_refusals": sum(not r["accepted"] for r in negatives),
        "passes": sum(r["passed"] for r in rows),
        "definition": (
            "Top-k hit requires expected document AND evidence substring in a chunk. "
            "In-scope pass: gate accepts AND top-5 hit. Out-of-scope pass: gate refuses. "
            "Hit rates are before gating. No LLM calls or factual-answer grading."
        ),
        "rows": rows,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Fail below 70% development pass rate.")
    args = parser.parse_args()
    report = evaluate()
    (ROOT / "eval/results.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    for label, count, total in [
        ("Top-1", report["top1_hits"], report["in_scope"]),
        ("Top-5", report["top5_hits"], report["in_scope"]),
        ("Correct refusals", report["correct_refusals"], report["out_of_scope"]),
        ("Pass rate", report["passes"], report["total"]),
    ]:
        print(f"{label}: {count}/{total} ({100 * count / total:.2f}%)")
    for row in report["rows"]:
        if not row["passed"]:
            print(f"FAIL {row['id']}: score={row['score']:.3f}, coverage={row['coverage']:.2f}")
    if args.check and report["passes"] / report["total"] < 0.70:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
