"""Hybrid retrieval (dense + BM25, reciprocal rank fusion) with an abstention gate."""
import math
import re
from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from rank_bm25 import BM25Okapi

from app import config
from app.services.embeddings import get_embedder
from app.services.vector_store import build_index

STOPWORDS = set("""a about am an and any are as at be been before by can could do does doing done for from
get got give gives has have how i if in into is it its know long many may me much my need of on or our
please should so some tell than that the their them then there these they this to us was we what when
where which who why will with would you your finbase offer offers provide provides available happen
happens charge charged charges there's i'm use take soon keep ready""".split())

# Everyday words customers use for terms the policies spell differently.
SYNONYMS = {
    "fd": "fixed deposit", "sip": "systematic investment plan", "kyc": "know your customer",
    "v-kyc": "video kyc", "break": "premature liquidation", "close": "foreclosure closed",
    "returned": "reversal reversed refund", "refund": "reversal", "bill": "statement balance",
    "forex": "foreign currency markup", "lost": "freeze block",
    "lowest": "minimum", "cheapest": "minimum", "largest": "maximum", "highest": "maximum",
    "money left": "debited", "get it back": "reversal credited back", "scam": "fraud",
    "salary": "income", "wake up": "reactivate reactivation",
}


def tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9]+(?:[.,][0-9]+)*", text.lower().replace("₹", " "))
    stems = []
    for word in words:
        word = word.replace(",", "")
        for suffix in ("ing", "ed", "es", "s"):
            if word.isalpha() and word.endswith(suffix) and len(word) - len(suffix) >= 3:
                word = word[: -len(suffix)]
                break
        if len(word) > 3 and word.endswith("e"):
            word = word[:-1]
        stems.append(word)
    return stems


_STOP_STEMS = set(tokenize(" ".join(STOPWORDS)))


def expand(query: str) -> str:
    extra = [v for k, v in SYNONYMS.items() if re.search(rf"\b{re.escape(k)}\b", query.lower())]
    return " ".join([query, *extra])


@dataclass
class Hit:
    id: str
    text: str
    metadata: dict
    similarity: float
    score: float


class Retriever:
    def __init__(self):
        data = build_index().get(include=["documents", "metadatas", "embeddings"])
        order = sorted(range(len(data["ids"])), key=lambda i: data["ids"][i])
        self.ids = [data["ids"][i] for i in order]
        self.texts = [data["documents"][i] for i in order]
        self.meta = [data["metadatas"][i] for i in order]
        self.matrix = np.array([data["embeddings"][i] for i in order])
        self.search_texts = [f"{config.DOCUMENTS[m['source']][1]} {m['section']} {t}"
                             for t, m in zip(self.texts, self.meta)]
        self.tokens = [tokenize(t) for t in self.search_texts]
        self.token_sets = [set(t) for t in self.tokens]
        self.bm25 = BM25Okapi(self.tokens)

    def idf(self, term: str) -> float:
        frequency = sum(term in s for s in self.token_sets)
        return math.log(1 + len(self.ids) / (1 + frequency))

    def section_chunks(self, hit: Hit) -> list[Hit]:
        """All chunks of the hit's section, so a split section can be quoted in full."""
        key = (hit.metadata["source"], hit.metadata["section"])
        return [hit if self.ids[i] == hit.id else
                Hit(self.ids[i], self.texts[i], self.meta[i], hit.similarity, hit.score)
                for i, m in enumerate(self.meta) if (m["source"], m["section"]) == key]

    def coverage(self, query: str, indices: list[int]) -> float:
        """IDF-weighted share of the question's content words found in the retrieved text.
        A rare word that appears nowhere (e.g. "home" loan) pulls this down sharply."""
        terms = {t for t in tokenize(query) if t not in _STOP_STEMS}
        if not terms:
            return 0.0
        present = set().union(*(self.token_sets[i] for i in indices))
        synonyms = set(tokenize(expand(query))) - set(tokenize(query))
        total = sum(self.idf(t) for t in terms)
        found = sum(self.idf(t) for t in terms if t in present)
        if synonyms and synonyms & present:          # a matched synonym earns partial credit
            found += 0.5 * (total - found)
        return found / total

    def search(self, query: str, top_k: int = config.TOP_K,
               mode: str = config.RETRIEVAL_MODE) -> tuple[list[Hit], float, float]:
        expanded = expand(query)
        vector = get_embedder().encode([expanded])[0]
        similarity = self.matrix @ vector
        lexical = self.bm25.get_scores(tokenize(expanded))
        rankings = []
        if mode in ("hybrid", "dense"):
            rankings.append(np.argsort(-similarity, kind="stable"))
        if mode in ("hybrid", "bm25"):
            rankings.append(np.argsort(-lexical, kind="stable"))

        fused = np.zeros(len(self.ids))
        for ranking in rankings:
            for rank, index in enumerate(ranking[:30]):
                fused[index] += 1 / (60 + rank + 1)
        best = [int(i) for i in np.argsort(-fused, kind="stable")[:top_k]]
        hits = [Hit(self.ids[i], self.texts[i], self.meta[i], float(similarity[i]), float(fused[i]))
                for i in best]
        top_similarity = max((h.similarity for h in hits), default=0.0)
        return hits, top_similarity, self.coverage(query, best)


@lru_cache(maxsize=1)
def get_retriever() -> Retriever:
    return Retriever()
