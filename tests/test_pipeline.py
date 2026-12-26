import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services import assistant, llm_service
from app.services.chunking import chunk_corpus
from app.services.embeddings import get_embedder
from app.services.preprocessing import clean_line
from app.services.retriever import get_retriever


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(scope="module")
def chunks():
    return chunk_corpus()


@pytest.fixture(autouse=True)
def no_real_llm(monkeypatch):
    monkeypatch.setattr(llm_service.config, "LLM_API_KEY", "")


def ask(client, question, conversation="t"):
    return client.post("/api/chat", json={"question": question, "conversation_id": conversation})


def test_rupee_symbol_is_restored_without_touching_words():
    assert clean_line("salary of n25,000 and in n1 slab") == "salary of ₹25,000 and in ₹1 slab"
    assert clean_line("Section 3 plan") == "Section 3 plan"


def test_every_document_is_chunked_with_metadata(chunks):
    assert {c.source for c in chunks} == {f"sample_{i}.pdf" for i in range(1, 7)}
    assert all(c.page > 0 and c.section and c.category for c in chunks)
    assert not any("(cid:" in c.text for c in chunks)


def test_tables_keep_column_names(chunks):
    assert any("Senior Citizen Rate (60+ yrs): 8.00% p.a." in c.text for c in chunks)


def test_repeated_faqs_are_collapsed(chunks):
    assert sum(c.kind == "faq" for c in chunks) == 60


def test_embeddings_are_normalised_384d():
    vector = get_embedder().encode(["foreclosure fee"])[0]
    assert vector.shape == (384,)
    assert abs(float(vector @ vector) - 1) < 1e-5


@pytest.mark.parametrize("question, source", [
    ("What is the minimum FD deposit?", "sample_1.pdf"),
    ("How long does UPI auto-reversal take?", "sample_2.pdf"),
    ("What is the Neo credit card cashback?", "sample_3.pdf"),
    ("Is the FinBase savings account zero balance?", "sample_4.pdf"),
    ("What is the loan foreclosure charge?", "sample_5.pdf"),
    ("Which documents are accepted for KYC?", "sample_6.pdf"),
])
def test_retrieval_finds_the_right_document(question, source):
    hits, _, _ = get_retriever().search(question)
    assert source in [h.metadata["source"] for h in hits[:3]]


def test_answer_is_grounded_and_cited(client):
    body = ask(client, "What is the foreclosure charge if I close my personal loan within 18 months?").json()
    assert body["grounded"] and "3%" in body["answer"]
    assert body["sources"][0]["document"] == "sample_5.pdf" and body["sources"][0]["page"] > 0


def test_unsupported_question_abstains_without_sources(client):
    body = ask(client, "Does FinBase offer a 30-year home loan?").json()
    assert not body["grounded"] and body["sources"] == []


def test_card_variants_are_not_mixed(client):
    assert "4,999" in ask(client, "What are the annual fees for the Metal card?").json()["answer"]


def test_follow_up_uses_the_previous_question(client):
    ask(client, "What is the interest rate for a 1-year fixed deposit?", "follow")
    body = ask(client, "What about senior citizens?", "follow").json()
    assert "fixed deposit" in body["standalone_question"] and "8.00%" in body["answer"]
    assert client.delete("/api/chat/follow").status_code == 204
    fresh = ask(client, "What about senior citizens?", "follow").json()
    assert fresh["standalone_question"] == "What about senior citizens?"


@pytest.mark.parametrize("payload", [{"question": "   "}, {"question": "x" * 501}, {}])
def test_invalid_requests_are_rejected(client, payload):
    assert client.post("/api/chat", json=payload).status_code == 422


def test_health_and_source_pdf(client):
    assert client.get("/api/health").json()["chunks"] > 100
    assert client.get("/documents/sample_1.pdf").status_code == 200


# --- LLM path, with the network call replaced ---------------------------------------------------

def with_llm(monkeypatch, reply):
    monkeypatch.setattr(llm_service.config, "LLM_API_KEY", "test-key")
    def fake(system, user):
        if isinstance(reply, Exception):
            raise reply
        return reply
    monkeypatch.setattr(llm_service, "_generate", fake)


def test_llm_answer_cites_only_retrieved_passages(monkeypatch):
    with_llm(monkeypatch, "The foreclosure charge is 3% before 24 months. [1]")
    result = assistant.ask("What is the personal loan foreclosure charge?", "llm-1")
    assert result["mode"] == "llm" and len(result["sources"]) == 1


def test_llm_invented_figure_is_rejected(monkeypatch):
    with_llm(monkeypatch, "The foreclosure charge is 7.25% of the principal. [1]")
    result = assistant.ask("What is the personal loan foreclosure charge?", "llm-2")
    assert result["mode"] == "extractive" and "7.25" not in result["answer"]


def test_llm_not_found_means_abstain(monkeypatch):
    with_llm(monkeypatch, "NOT_FOUND")
    result = assistant.ask("What is the personal loan foreclosure charge?", "llm-3")
    assert not result["grounded"] and result["sources"] == []


def test_llm_outage_falls_back_to_quoting_policy(monkeypatch):
    with_llm(monkeypatch, llm_service.LLMError("timeout"))
    result = assistant.ask("What is the personal loan foreclosure charge?", "llm-4")
    assert result["grounded"] and result["mode"] == "extractive"
