"""Answer without an LLM by quoting the most relevant lines of the retrieved policy."""
import re

from app.services.embeddings import get_embedder
from app.services.retriever import Hit, expand, get_retriever, tokenize

FAQ_MATCH = 0.86
MAX_LINES = 7
# Line-ranking weights, chosen by grid search on dev_questions.json (app/evaluation/tune.py).
LINE_WEIGHT = 0.7
SECTION_WEIGHT = 0.2
RANK_PRIOR = 0.02
FAQ_PENALTY = 0.0
CARD_VARIANTS = set(tokenize("neo luxe metal"))
# An FAQ is only reused when it is about the same audience, product and direction as the question.
QUALIFIERS = CARD_VARIANTS | set(tokenize("senior minimum maximum"))
SECTION_PREFIX = re.compile(r"^(?:(?:Under|As per|According to)[^,]*?Section [\d.]+[^,]*, )", re.I)
# The source FAQs often cite the wrong section number, so it is removed from quoted answers.
SECTION_MENTION = re.compile(r",? (?:as (?:outlined|detailed) in|as per|under|in) Section [\d.]+", re.I)


def _numbers(text: str) -> set[str]:
    return set(re.findall(r"\d+", text.replace(",", "")))


def _tidy(answer: str) -> str:
    answer = SECTION_PREFIX.sub("", answer)
    answer = re.sub(r"^(No\. |Yes, )(?:Under|As per)[^,]*, ", r"\1", answer)
    answer = SECTION_MENTION.sub("", answer)
    answer = re.sub(r"^(No\. |Yes, )([a-z])", lambda m: m.group(1) + (m.group(2).upper() if "." in m.group(1) else m.group(2)), answer)
    return answer[:1].upper() + answer[1:]


def _lines(hit: Hit) -> list[tuple[int, str]]:
    """Quotable lines of a policy chunk; bare sub-headings carry no information."""
    return [(position, line) for position, line in enumerate(hit.text.split("\n"))
            if len(line) > 15 and (not line.endswith(":") or _numbers(line))]


def _bullets(lines: list[str]) -> str:
    return "\n".join(line if line.startswith("•") else f"• {line}" for line in dict.fromkeys(lines))


def answer_extractively(question: str, hits: list[Hit]) -> tuple[str, list[Hit]]:
    embedder, index = get_embedder(), get_retriever()
    plain, query = embedder.encode([question, expand(question)])
    numbers = _numbers(question)

    faqs = [h for h in hits if h.metadata["kind"] == "faq"]
    if faqs:
        scores = embedder.encode([h.metadata["faq_question"] for h in faqs]) @ plain
        best = int(scores.argmax())
        match = faqs[best]
        asked, listed = (set(tokenize(t)) & QUALIFIERS
                         for t in (question, match.metadata["faq_question"]))
        if scores[best] >= FAQ_MATCH and asked == listed \
                and numbers == _numbers(match.metadata["faq_question"]):
            support = [h for h in hits if h.metadata["kind"] == "policy"
                       and h.metadata["source"] == match.metadata["source"]][:1]
            return _tidy(match.metadata["faq_answer"]), [match, *support]

    candidates = []          # (hit, position, line)
    for hit in hits:
        if hit.metadata["kind"] == "faq":
            # An FAQ about "3 days" must not answer a question about "5 days".
            if not numbers or numbers == _numbers(hit.metadata["faq_question"]):
                candidates.append((hit, 0, _tidy(hit.metadata["faq_answer"])))
            continue
        candidates.extend((hit, position, line) for position, line in _lines(hit))
    # A question naming one card must never be answered from another card's terms.
    variants = set(tokenize(question)) & CARD_VARIANTS
    if len(variants) == 1:
        def about(hit: Hit, line: str) -> set[str]:
            title = set(tokenize(hit.metadata["section"])) & CARD_VARIANTS
            return title or (set(tokenize(line)) & CARD_VARIANTS)
        matching = [c for c in candidates if not about(c[0], c[2]) or variants <= about(c[0], c[2])]
        candidates = matching or candidates
    if not candidates:
        return "", []

    vectors = embedder.encode([f"{h.metadata['section']}: {line}" for h, _, line in candidates])
    terms = set(tokenize(expand(question)))
    total = sum(index.idf(t) for t in terms) or 1.0

    def overlap(text: str) -> float:
        return sum(index.idf(t) for t in terms & set(tokenize(text))) / total

    scores = [float(v @ query)
              + LINE_WEIGHT * overlap(line)
              + SECTION_WEIGHT * overlap(h.metadata["section"])
              - RANK_PRIOR * hits.index(h)
              - (FAQ_PENALTY if h.metadata["kind"] == "faq" else 0.0)
              for v, (h, _, line) in zip(vectors, candidates)]
    top = max(range(len(scores)), key=scores.__getitem__)
    chosen = candidates[top][0]
    if chosen.metadata["kind"] == "faq":
        return candidates[top][2], [chosen]

    # A short section is quoted whole (even if split into two chunks) so no condition is lost.
    def section_of(hit: Hit) -> tuple:
        return hit.metadata["source"], hit.metadata["section"]

    mine = [i for i, c in enumerate(candidates) if section_of(c[0]) == section_of(chosen)]
    whole = [(h, p, line) for h in index.section_chunks(chosen) for p, line in _lines(h)]
    if len(whole) <= MAX_LINES:
        whole.sort(key=lambda c: (c[0].metadata["page"], c[1]))
        used = list({c[0].id: c[0] for c in whole}.values())
        return _bullets([line for _, _, line in whole]), used
    if len(mine) > MAX_LINES:
        mine = sorted(mine, key=lambda i: -scores[i])[:MAX_LINES]
    mine.sort(key=lambda i: (candidates[i][0].metadata["page"], candidates[i][1]))
    used = list({candidates[i][0].id: candidates[i][0] for i in mine}.values())
    return _bullets([candidates[i][2] for i in mine]), used
