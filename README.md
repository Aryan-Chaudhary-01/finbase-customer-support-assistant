# FinBase Customer Support Assistant

A Retrieval-Augmented Generation (RAG) assistant that answers customer questions from six FinBase policy documents, shows its sources, and says so when the documents don't contain the answer.

**Live URL:** https://finbase-support-assistant-qp45.onrender.com · **Demo video:** https://drive.google.com/file/d/1CxL7-kP7fhsT02jO9EHU_dpzJCaOE_hX/view?usp=sharing

## Problem statement
Support answers about rates, fees and limits must come from company policy, not from a model's general knowledge. Every answer must be traceable, and unknown questions must not be guessed.

## Features
- Answers with document, section, page, excerpt and a link into the PDF
- Abstains on questions outside the knowledge base
- Follow-up questions ("What about senior citizens?")
- Hybrid search (vector + BM25), relevance gate, figure and citation checks
- Works with Gemini, or without any API key by quoting the retrieved policy
- Responsive React interface, REST API, tests, automated evaluation, Docker

## Technology stack
| Part | Choice | Why |
|---|---|---|
| API | FastAPI | typed validation, automatic API docs |
| PDF | pdfplumber | reliable table extraction, MIT licence |
| Splitting | LangChain text splitters | recursive splitting inside a section |
| Embeddings | all-MiniLM-L6-v2 on ONNX Runtime | free, no PyTorch, about 320 MB RAM in total |
| Vector DB | ChromaDB | persistent, simple, stores metadata |
| LLM | Gemini (optional) | free tier; only sees retrieved passages |
| UI | React + Vite | small, fast build |

## System architecture
![Architecture](architecture.png)

## Dataset
| File | Topic |
|---|---|
| sample_1.pdf | Fixed deposits and wealth products |
| sample_2.pdf | Payments, UPI and refunds |
| sample_3.pdf | Credit cards |
| sample_4.pdf | Savings accounts |
| sample_5.pdf | Personal loans |
| sample_6.pdf | KYC, compliance and security |

### What the data actually looks like
- The rupee sign extracts as a stray `n` (`n25,000`). It is restored before indexing.
- Sections 7–20 of each file are copied templates, and the 100 FAQs in each file repeat about 10. Copies are merged only when all amounts and limits are identical, which leaves 139 distinct chunks.
- Several FAQs cite wrong section numbers (foreclosure is in 6.2, the FAQ says 4.2). Citations here come from the document structure, never from that text.

### Source inconsistencies to raise with the document owner
- **UPI compensation:** Section 2 says ₹100/day beyond T+2; the Section 21 table says beyond T+5 for merchant, ATM and card failures.
- **Loan stamp duty / e-mandate:** ₹150–400 in Section 4.2, ₹150–350 in Section 21.
- **Luxe fee waiver:** "preceding membership year" in Section 1.2, "previous calendar year" in the FAQ.
- **Typos:** loan cancellation fee `₹1,00,0`, contactless limit `₹5,00,0`.

## Preprocessing and chunking
Lines are read in page order; tables become self-describing rows (a table continuing onto the next page keeps its header). Chunks follow sections and subsections (700 characters, 100 overlap), and each unique FAQ is one chunk. Metadata: source, page, section, category, type.

## Retrieval strategy
Cosine search and BM25 are combined with reciprocal rank fusion; a small synonym list maps everyday words (FD, break, scam) to policy wording. A question is answered only if the best similarity is at least 0.40 and the rare words of the question actually appear in the retrieved text. Category filtering is not forced, because questions such as UPI limits span two documents.

## LLM and prompt strategy
The prompt (`backend/app/services/llm_service.py`) restricts the model to numbered passages, requires a citation per fact, returns `NOT_FOUND` when unsupported, and treats context and question as data (prompt-injection guard). The backend rejects any answer containing a figure that is not in the passages, and builds source cards from retrieved metadata.

Without a key, or if the call fails, the app quotes the most relevant policy section. Line-ranking weights were chosen by grid search on `dev_questions.json`.

## API
Interactive docs at `/docs`.

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/chat` | `{"question": "...", "conversation_id": "..."}` |
| DELETE | `/api/chat/{conversation_id}` | clear a conversation |
| GET | `/api/health` | status, chunk count, answer mode |
| GET | `/documents/{file}` | source PDF |

The reply contains `answer`, `sources[]`, `grounded`, `mode` (`llm`, `extractive`, `none`), `standalone_question` and `relevance`.

## Installation and running
Needs Python 3.13 and Node 22. The first run downloads the embedding model (about 90 MB).

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # Windows: copy .env.example .env
uvicorn app.main:app --reload
```

In a second terminal:

```bash
cd frontend
npm install
npm run dev                     # http://localhost:5173
```

Or run everything in one container:

```bash
docker build -t finbase .
docker run -p 8000:8000 finbase
```

## Environment variables
See `backend/.env.example`. Never commit `.env`.

## Deployment (Render)
[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Aryan-Chaudhary-01/finbase-customer-support-assistant)

1. Push this repository to GitHub.
2. On render.com choose **New → Blueprint** and select the repository (`render.yaml` is read automatically).
3. Enter `LLM_API_KEY` (from Google AI Studio), or leave it empty.
4. Open the URL, try one question per category, then add the URL to the top of this file.

One service serves both the UI and the API. The index is built into the image, so restarts lose nothing. Conversation memory is per process and resets on restart.

## Evaluation
```bash
cd backend
python -m app.evaluation.evaluate --compare       # test set + configuration comparison
python -m app.evaluation.evaluate --set holdout
cd .. && pytest
```

Retrieval relevance is defined by evidence phrases, so it does not depend on chunk boundaries. An answer is correct when it contains the expected values.

| Metric (no-LLM mode) | Test (38 q) | Held-out (18 q) |
|---|---|---|
| Recall@5 | 0.928 | 0.976 |
| MRR | 0.932 | 0.952 |
| Answer correctness | 93% (28/30) | 79% (11/14) |
| Citation accuracy | 93% | 86% |
| Figures supported by cited text | 100% | 100% |
| Abstention on unanswerable | 8/8 | 4/4 |

**Read the two columns honestly.** The first run on the test set scored 77%; top-K, synonyms and ranking were then improved after looking at its failures, so 93% is optimistic. The held-out set was not used for any fix, so 79% is the better estimate. **The Gemini path has only been tested with a stubbed model;** run the evaluation with a key to measure it (writes `results_llm.md`).

Full tables: [`results.md`](backend/app/evaluation/results.md), [`results_holdout.md`](backend/app/evaluation/results_holdout.md). Hybrid search gave the best MRR; 400-character chunks ranked worse and 1000 gave similar results to 700.

## Limitations
- Quoting mode can pick a neighbouring section (e.g. UPI instead of IMPS limit) and returns whole sections rather than a written answer.
- The relevance gate sometimes refuses valid questions phrased very differently from the policy.
- English only; follow-up detection is rule-based without an LLM.
- Precision@K is low by construction: most questions have only one to three relevant chunks.

## Future improvements
Cross-encoder reranking, a larger evaluation set written by a second person, streaming, persistent conversation storage, rate limiting, and resolving the source inconsistencies above.
