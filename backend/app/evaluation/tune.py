"""Grid search for the line-ranking weights on the development questions only."""
import itertools
import json
from pathlib import Path

from app.services import extractive
from app.services.retriever import get_retriever

DEV = json.loads((Path(__file__).parent / "dev_questions.json").read_text(encoding="utf-8"))


def score(cases) -> tuple[int, int]:
    correct, length = 0, 0
    for case, hits in cases:
        answer, _ = extractive.answer_extractively(case["question"], hits)
        correct += all(m.lower() in answer.lower() for m in case["must_contain"])
        length += len(answer)
    return correct, -length          # ties go to the shorter answers


def main() -> None:
    index = get_retriever()
    cases = [(c, index.search(c["question"])[0]) for c in DEV if c["expected_source"]]
    grid = itertools.product([0.2, 0.35, 0.5, 0.7], [0.0, 0.1, 0.2, 0.35], [0.0, 0.02, 0.05], [0.0, 0.05, 0.12])
    results = []
    for weights in grid:
        (extractive.LINE_WEIGHT, extractive.SECTION_WEIGHT,
         extractive.RANK_PRIOR, extractive.FAQ_PENALTY) = weights
        results.append((score(cases), weights))
    for (correct, length), weights in sorted(results, reverse=True)[:5]:
        print(f"{correct}/{len(cases)} avg_chars={-length // len(cases)} weights={weights}")


if __name__ == "__main__":
    main()
