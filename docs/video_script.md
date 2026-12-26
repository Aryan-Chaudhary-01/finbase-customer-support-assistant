# 5-minute video script

Keep open before recording: the live app, `architecture.png`, and the README evaluation table. Target 4:45.

| Time | Show | Say |
|---|---|---|
| 0:00–0:30 | App home screen | FinBase needs support answers that come only from its six policy documents, with proof, and an honest "not found" when they don't. |
| 0:30–1:10 | architecture.png | Two flows. Ingestion: extract, clean, chunk, embed, store in ChromaDB. Query: hybrid retrieval, relevance gate, grounded answer, citations built by the backend. |
| 1:10–2:00 | README "What the data actually looks like" | The data had traps: the rupee sign extracted as the letter n; 100 FAQs per file were about 10 repeated; FAQs cite wrong section numbers; two policies disagree on UPI compensation. Chunking is by section and FAQ, 700 characters with 100 overlap, tables kept with column names. |
| 2:00–2:40 | retriever.py, llm_service.py | MiniLM on ONNX fits a free host. Vector search catches meaning, BM25 catches exact terms like U69. The LLM sees only retrieved passages, and an answer with an unknown figure is rejected. Trade-off: with no key the app quotes policy text, which is safe but less fluent. |
| 2:40–3:20 | Evaluation table | 38 test questions and 18 held-out. Test went from 77% to 93% after fixes; held-out is 79% and is the honest number. All unanswerable questions were refused. |
| 3:20–4:30 | Live app | Ask: (1) minimum SIP amount, (2) failed UPI payment refund, (3) foreclosure charge within 18 months, then open the source and the PDF, (4) Video KYC documents, (5) 30-year home loan. |
| 4:30–4:50 | README limitations | Challenges: repetitive documents and keeping products apart (Metal vs Luxe card). Next: reranker, bigger evaluation set, streaming. |

Rehearse the five questions on the deployed app first. Say "Gemini" answers only if the key is set there; `/api/health` shows `answer_mode`.
