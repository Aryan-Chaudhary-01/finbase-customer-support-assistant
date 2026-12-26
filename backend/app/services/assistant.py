"""The RAG flow: resolve follow-up -> retrieve -> check relevance -> answer -> cite."""
import logging
import time

from app import config
from app.services import llm_service, memory
from app.services.extractive import answer_extractively
from app.services.retriever import Hit, get_retriever

log = logging.getLogger("finbase")

ABSTAIN = ("I couldn't find information about this in the FinBase knowledge base. "
           "Please contact FinBase customer support for clarification.")


def _source(hit: Hit) -> dict:
    meta = hit.metadata
    return {"document": meta["source"], "title": config.DOCUMENTS[meta["source"]][1],
            "section": meta["section"], "page": meta["page"], "excerpt": hit.text,
            "relevance": round(max(hit.similarity, 0.0), 3)}


def _standalone(question: str, conversation_id: str) -> str:
    previous = memory.last_question(conversation_id)
    if not previous or not memory.is_follow_up(question):
        return question
    if llm_service.enabled():
        try:
            return llm_service.rewrite_follow_up(previous, question)
        except llm_service.LLMError as error:
            log.warning("follow-up rewrite failed: %s", error)
    return f"{previous} {question}"


def ask(question: str, conversation_id: str) -> dict:
    started = time.perf_counter()
    query = _standalone(question, conversation_id)
    hits, similarity, coverage = get_retriever().search(query)

    answer, used, mode = "", [], "none"
    if similarity >= config.MIN_SIMILARITY and coverage >= config.MIN_COVERAGE:
        if llm_service.enabled():
            try:
                answer, used = llm_service.answer_with_llm(query, hits)
                mode = "llm"
            except llm_service.LLMError as error:
                log.warning("LLM unavailable or rejected, quoting policy instead: %s", error)
                answer, used = answer_extractively(query, hits)
                mode = "extractive"
        else:
            answer, used = answer_extractively(query, hits)
            mode = "extractive"

    grounded = bool(answer)
    if grounded:
        memory.remember(conversation_id, query)
    log.info("q=%r grounded=%s mode=%s sim=%.2f cov=%.2f ms=%.0f", question[:80], grounded, mode,
             similarity, coverage, (time.perf_counter() - started) * 1000)
    return {"answer": answer or ABSTAIN, "sources": [_source(h) for h in used],
            "grounded": grounded, "mode": mode, "standalone_question": query,
            "relevance": {"similarity": round(similarity, 3), "coverage": round(coverage, 3)}}
