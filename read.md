1. What This Exact Product DoesThink of this as a B2B Document Intelligence & Knowledge Infrastructure Engine (similar to the core retrieval and evaluation backbone behind tools like Glean, Hebbia, or enterprise internal copilots).An organization (a "Tenant") signs up, uploads messy internal documents (PDFs, Markdown, CSVs, technical specs, policy docs), assigns access permissions to different teams (e.g., engineering, hr, finance), and queries that knowledge base via API or a clean web dashboard.Unlike a basic "Chat with PDF" demo, this product solves four production problems:Strict Multi-Tenant & Role-Based Isolation: Tenant A can never leak context into Tenant B, and an intern in engineering cannot retrieve confidential finance chunks—enforced at the database/index query level before the LLM ever sees a single token.Exact + Semantic Hybrid Search: If a user searches "Error code E-4021" or "SLA clause 4.2b", pure vector search fails because embeddings smooth over exact codes. Your engine runs Dense Vector Search + Sparse Keyword Search (BM25) in parallel, merges them via Reciprocal Rank Fusion (RRF), and refines the top candidates with a Cross-Encoder Reranker.   Verifiable Sentence-Level Citations & Refusal Guardrails: Every claim in the generated answer includes inline citation tags ([doc_id:page:chunk]) mapped directly to the exact highlighted source text. If the retrieved context scores below a confidence threshold, the system deterministically refuses to answer ("Insufficient evidence in authorized documents") instead of hallucinating.Automated Regression & Quality Evaluation (CI/CD for RAG): Whenever you change chunk sizes, swap embedding models, or tweak prompts, a built-in evaluation suite runs against a golden test dataset and logs Faithfulness, Context Precision, Recall@5, P95 Latency, and Cost-per-Query.2. Recommended Tech Stack (Production-Grade & Resume-Ready)LayerTechnology ChoiceWhy This Choice Stands Out to AI Hiring ManagersBackend APIFastAPI (Python 3.11+) + Pydantic v2Async request handling, strict schema validation, OpenAPI docs out of the box.Primary Database & Vector StorePostgreSQL + pgvector + pg_trgm / tsvector (or Qdrant + Postgres)Keeps relational tenant/RBAC metadata, full-text BM25/TSVector search, and HNSW vector indexes inside one transactional engine (zero sync drift between metadata and vectors).Document Parsing & ChunkingDocling or PyMuPDF (fitz) + UnstructuredPreserves tables, headings, page numbers, and section hierarchy instead of breaking tables into garbage text.Embeddings & RerankingOpenAI text-embedding-3-small (or open-weights BAAI/bge-m3) + Cross-Encoder Reranker (BAAI/bge-reranker-v2-m3 or Cohere Rerank)Shows you understand two-stage retrieval (fast bi-encoder recall → high-precision cross-encoder reranking).LLM Generation & Structured OutputInstructor / Pydantic Structured Outputs (OpenAI / Gemini / local vLLM)Guarantees deterministic JSON responses containing {answer, citations[], confidence_score, is_grounded}.Async Ingestion QueueRedis + Celery (or ARQ)Large PDFs are parsed, chunked, and embedded asynchronously with job status tracking—never blocking HTTP requests.Evaluation & ObservabilityRAGAS + custom Python eval runner + OpenTelemetry / Prometheus metricsMeasures retrieval and generation quality mathematically rather than "vibe checking".Frontend DashboardReact.js + TypeScript + Tailwind CSSClean multi-tenant workspace switcher, document uploader, split-screen Q&A with clickable source citations, and an Eval Metrics dashboard.Deployment & DevOpsDocker + Docker Compose + GitHub ActionsOne-command local startup (docker-compose up) + automated CI running unit tests and RAG eval checks on PRs.3. System Architecture (End-to-End Data Flow)Plaintext[1. INGESTION PIPELINE (Async)]
Upload PDF/MD/CSV (tenant_id, allowed_roles)
   │
   ▼
Layout-Aware Parser (extracts text, tables, page_num, section_title)
   │
   ▼
Semantic / Recursive Markdown Chunking (parent-child or 512-token chunks w/ 15% overlap)
   │
   ├──► Generate Dense Embedding (pgvector HNSW index)
   └──► Generate Lexical Tokens (PostgreSQL tsvector / BM25 index)

[2. RETRIEVAL & GENERATION PIPELINE (Sync < 1.2s)]
User Query + JWT (extracts tenant_id, user_roles)
   │
   ▼
Pre-Filter Security Gate: WHERE tenant_id = :tid AND allowed_roles && :user_roles
   │
   ├──► Branch A: Dense Vector Search (Top-25 candidates)
   └──► Branch B: Sparse Keyword / BM25 Search (Top-25 candidates)
   │
   ▼
Reciprocal Rank Fusion (RRF): score = 1/(k + rank_dense) + 1/(k + rank_sparse) → Top-15
   │
   ▼
Cross-Encoder Reranker (scores query + chunk pairs together) → Top-5
   │
   ▼
Confidence Gate: If max(rerank_score) < threshold ──► Return Safe Refusal
   │
   ▼
Constrained LLM Generation (Structured JSON with exact [chunk_id] citations)
   │
   ▼
Citation Verifier (validates every cited chunk_id exists in Top-5) → Response + Latency/Cost Log
4. Core Features & Modules You Must CoverModule A: Multi-Tenant Auth & Row-Level Security (RBAC)Implement a clean data model: tenants, users, documents, and document_chunks.Every chunk stores tenant_id (UUID) and access_roles (TEXT[], e.g., ['admin', 'engineering']).Crucial Engineering Detail: Apply metadata filtering inside the retrieval query (pre-filtering), not after fetching top vectors. If you post-filter, an unauthorized document might take up the top 5 spots and leave the user with zero results.   Module B: Layout-Aware Ingestion & ChunkingDo not just split raw strings every 500 characters.Extract structural metadata: file_name, page_number, section_header, and chunk_index.Keep tables intact as Markdown tables so financial or technical specs remain readable by both BM25 and the LLM.Module C: Two-Stage Hybrid Retrieval EngineStage 1 (Wide Recall): Run dense cosine similarity and keyword search concurrently. Merge using Reciprocal Rank Fusion (RRF) (k = 60) because raw BM25 scores and cosine similarities live on incompatible numerical scales.Stage 2 (High Precision): Pass the top 15 fused chunks into a Cross-Encoder Reranker (BAAI/bge-reranker-v2-m3). Cross-encoders process (query, chunk) jointly, catching subtle relevance signals that bi-encoder embeddings miss. Keep the top 5 chunks.   Module D: Grounded Generation & Hallucination GuardrailsForce the LLM to return a strict Pydantic schema:JSON{
  "answer": "According to the Q3 SLA policy, API uptime must remain at 99.95% [c1].",
  "citations": [
    {
      "citation_id": "c1",
      "chunk_id": "uuid-8912",
      "document_name": "enterprise_sla_v2.pdf",
      "page_number": 4,
      "quote": "Enterprise tier guarantees 99.95% monthly API availability."
    }
  ],
  "grounded": true
}
Add a post-generation verification step that strips any citation tag not present in the retrieved context and flags ungrounded claims.Module E: Automated Evaluation & Benchmark Harness (Your Secret Weapon)Create a /evals directory with a curated test dataset (golden_dataset.json containing 50+ Q&A pairs across normal conceptual questions, exact-keyword/error-code lookups, multi-hop questions, and out-of-scope unanswerable questions).Run and log four retrieval configurations side-by-side:Baseline: Dense Vector Search OnlyLexical: BM25 Keyword Search OnlyHybrid: Dense + BM25 (RRF)Production Pipeline: Hybrid (RRF) + Cross-Encoder RerankerGenerate a real benchmark table in your README.md comparing:Recall@5 & MRR@5 (Retrieval accuracy)Faithfulness & Answer Relevancy (via RAGAS)Hallucination / Refusal Accuracy (on unanswerable adversarial questions)P50 / P95 End-to-End Latency (ms)Average Cost per 1,000 Queries ($)5. Step-by-Step Development Roadmap (2-Week Execution Plan)Days 1–2 (Infrastructure & Schema): Set up FastAPI, PostgreSQL (pgvector), Redis, and Docker Compose. Design SQLAlchemy/Alembic schemas for tenants, RBAC roles, documents, and chunks (with both vector(1536) HNSW index and GIN full-text index).Days 3–4 (Ingestion Worker): Build the async Celery worker to parse PDFs/Markdown, preserve page/section metadata, chunk text, generate embeddings, and store everything atomically per tenant.Days 5–7 (Hybrid Retrieval + Reranker): Implement dense search, keyword search, RRF fusion logic, and the Cross-Encoder reranking stage. Verify strict tenant + role isolation with automated security tests.Days 8–9 (Grounded Generation & Citations): Build the /v1/query endpoint with structured JSON outputs, confidence thresholding (safe refusal), and citation verification.Days 10–11 (Evaluation Suite & Benchmarking): Build the 50-question golden dataset (including exact-identifier queries and out-of-scope traps). Run RAGAS + latency benchmarks across all 4 retrieval modes and save the results.Days 12–13 (Minimalist React UI): Build a clean, dark-themed developer dashboard with 3 views: Tenant/Role Switcher, Document Ingestion & Chunk Inspector, and Split-Screen Chat + Live Evaluation Metrics.Day 14 (Documentation & Polish): Add a Mermaid architecture diagram, paste your real benchmark table into README.md, record a 45-second GIF showing hybrid search + clickable citations + RBAC isolation in action, and push to GitHub.6. Repository Structure (Clean & Modular)Plaintextenterprise-hybrid-rag/
├── backend/
│   ├── app/
│   │   ├── api/v1/          # /ingest, /query, /documents, /evals
│   │   ├── core/            # config, auth, tenant_rbac, telemetry
│   │   ├── ingestion/       # parser, chunker, embedder, celery_worker
│   │   ├── retrieval/       # dense.py, sparse_bm25.py, rrf.py, reranker.py
│   │   ├── generation/      # prompts.py, structured_llm.py, citation_verifier.py
│   │   └── models/          # SQLAlchemy + Pydantic schemas
│   └── tests/               # unit tests + multi-tenant isolation tests
├── evals/
│   ├── golden_dataset.json  # 50+ curated test cases (conceptual, exact-match, adversarial)
│   ├── run_benchmark.py     # compares Dense vs BM25 vs Hybrid vs Hybrid+Rerank
│   └── results/             # JSON & Markdown benchmark reports
├── frontend/                # React + TypeScript UI (Chat + Citation Viewer + Metrics)
├── docker-compose.yml       # FastAPI, Postgres+pgvector, Redis, Worker, Frontend
└── README.md                # Architecture diagram, benchmark table, quickstart