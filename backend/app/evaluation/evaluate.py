"""Measure retrieval and answers on the held-out test set.

    python -m app.evaluation.evaluate             # current configuration
    python -m app.evaluation.evaluate --compare   # also compare retrieval settings
"""
import argparse
import json
import re
import statistics
import tempfile
import time
from pathlib import Path

from app import config
from app.services import assistant, llm_service, memory, retriever, vector_store

HERE = Path(__file__).parent
QUESTIONS: list[dict] = []


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text.replace("*", "")).lower().replace("n10;", "₹10;")


def _relevant(case: dict, source: str, text: str) -> bool:
    return source == case["expected_source"] and any(_norm(e) in _norm(text) for e in case["evidence"])


def evaluate_retrieval(top_k: int, mode: str) -> dict:
    index = retriever.get_retriever()
    precision, recall, reciprocal, hit = [], [], [], []
    for case in (c for c in QUESTIONS if c["expected_source"]):
        hits, _, _ = index.search(case["question"], top_k=top_k, mode=mode)
        flags = [_relevant(case, h.metadata["source"], h.text) for h in hits]
        total = sum(_relevant(case, m["source"], t) for t, m in zip(index.texts, index.meta))
        if not total:
            raise ValueError(f"No chunk holds the evidence for: {case['question']}")
        precision.append(sum(flags) / top_k)
        recall.append(sum(flags) / total)
        reciprocal.append(1 / (flags.index(True) + 1) if True in flags else 0)
        hit.append(any(flags))
    mean = statistics.mean
    return {"precision": mean(precision), "recall": mean(recall), "mrr": mean(reciprocal), "hit": mean(hit)}


def evaluate_answers() -> tuple[dict, list[dict]]:
    rows = []
    for number, case in enumerate(QUESTIONS):
        started = time.perf_counter()
        result = assistant.ask(case["question"], f"eval-{number}")
        elapsed = (time.perf_counter() - started) * 1000
        memory.reset(f"eval-{number}")
        answer, sources = result["answer"], result["sources"]
        row = {"question": case["question"], "type": case["type"], "expected": case["expected_answer"],
               "answer": answer, "grounded": result["grounded"], "mode": result["mode"], "ms": elapsed}
        if case["expected_source"]:
            row["correct"] = result["grounded"] and all(_norm(m) in _norm(answer) for m in case["must_contain"])
            row["cited"] = any(s["document"] == case["expected_source"] and
                               (case["expected_section"] in s["section"]
                                or any(_norm(e) in _norm(s["excerpt"]) for e in case["evidence"]))
                               for s in sources)
            if result["grounded"]:
                context = " ".join(f"{s['section']} {s['excerpt']}" for s in sources)
                figures = set(re.findall(r"\d+(?:\.\d+)?", re.sub(r"\[\d+\]", "", answer.replace(",", ""))))
                row["supported"] = figures <= set(re.findall(r"\d+(?:\.\d+)?", context.replace(",", "")))
        else:
            row["correct"] = not result["grounded"]
        rows.append(row)

    answerable = [r for r in rows if r["type"] != "unanswerable"]
    unanswerable = [r for r in rows if r["type"] == "unanswerable"]
    supported = [r["supported"] for r in answerable if "supported" in r]
    share = lambda items: f"{sum(items)}/{len(items)} ({sum(items) / len(items):.0%})"
    summary = {
        "Answer correctness (answerable)": share([r["correct"] for r in answerable]),
        "Citation accuracy": share([r["cited"] for r in answerable]),
        "Figures supported by cited text": share(supported),
        "Correct abstention (unanswerable)": share([r["correct"] for r in unanswerable]),
        "Hallucination rate (unanswerable answered)": share([not r["correct"] for r in unanswerable]),
        "Median latency": f"{statistics.median(r['ms'] for r in rows):.0f} ms",
    }
    return summary, rows


def compare() -> list[str]:
    lines = ["", "## Configuration comparison (retrieval only)", "",
             "| Chunk size / overlap | Mode | Top-K | Precision@K | Recall@K | MRR | Hit@K |",
             "|---|---|---|---|---|---|---|"]
    original = (config.CHUNK_SIZE, config.CHUNK_OVERLAP, config.VECTOR_DB_PATH)
    runs = [((700, 100), [(m, k) for m in ("dense", "bm25", "hybrid") for k in (3, 4, 5)]),
            ((400, 60), [("hybrid", 4)]), ((1000, 150), [("hybrid", 4)])]
    for (size, overlap), settings in runs:
        with tempfile.TemporaryDirectory() as scratch:
            config.CHUNK_SIZE, config.CHUNK_OVERLAP, config.VECTOR_DB_PATH = size, overlap, scratch
            vector_store._client.cache_clear()
            retriever.get_retriever.cache_clear()
            for mode, k in settings:
                m = evaluate_retrieval(k, mode)
                lines.append(f"| {size} / {overlap} | {mode} | {k} | {m['precision']:.3f} | "
                             f"{m['recall']:.3f} | {m['mrr']:.3f} | {m['hit']:.3f} |")
    config.CHUNK_SIZE, config.CHUNK_OVERLAP, config.VECTOR_DB_PATH = original
    vector_store._client.cache_clear()
    retriever.get_retriever.cache_clear()
    return lines


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--compare", action="store_true")
    parser.add_argument("--set", default="test", choices=["test", "holdout"])
    args = parser.parse_args()
    QUESTIONS[:] = json.loads((HERE / f"{args.set}_questions.json").read_text(encoding="utf-8"))

    retrieval = evaluate_retrieval(config.TOP_K, config.RETRIEVAL_MODE)
    summary, rows = evaluate_answers()
    mode = f"LLM ({config.LLM_MODEL})" if llm_service.enabled() else "extractive (no LLM key)"
    out = ["# Evaluation results", "",
           f"Answer mode: **{mode}**. Test questions: {len(QUESTIONS)}. "
           f"Chunk {config.CHUNK_SIZE}/{config.CHUNK_OVERLAP}, {config.RETRIEVAL_MODE}, top-{config.TOP_K}.",
           "", "## Retrieval", "",
           f"| Precision@{config.TOP_K} | Recall@{config.TOP_K} | MRR | Hit@{config.TOP_K} |", "|---|---|---|---|",
           f"| {retrieval['precision']:.3f} | {retrieval['recall']:.3f} | {retrieval['mrr']:.3f} | {retrieval['hit']:.3f} |",
           "", "## Answers", "", "| Metric | Result |", "|---|---|"]
    out += [f"| {k} | {v} |" for k, v in summary.items()]
    out += ["", "## Per question", "", "| Question | Type | Expected | Actual (start) | Status |", "|---|---|---|---|---|"]
    for r in rows:
        actual = " ".join(r["answer"].replace("|", "/").split())[:90]
        status = "Pass" if r["correct"] and r.get("cited", True) else "Fail"
        out.append(f"| {r['question']} | {r['type']} | {r['expected']} | {actual} | {status} |")
    if args.compare:
        out += compare()
    suffix = ("" if args.set == "test" else f"_{args.set}") + ("_llm" if llm_service.enabled() else "")
    name = f"results{suffix}.md"
    (HERE / name).write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
