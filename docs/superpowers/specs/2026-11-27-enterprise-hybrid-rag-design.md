# Design Specification: Enterprise Multi-Tenant Hybrid RAG Engine

**Date:** 2026-11-27  
**Status:** Approved  
**Author:** AI Agent & Engineer  

---

## 1. System Overview & Objectives

The **Enterprise Multi-Tenant Hybrid RAG Engine** is an industrial-grade B2B Document Intelligence and Knowledge Retrieval Infrastructure Engine. It enables organizations (tenants) to ingest complex internal documents (PDFs, Markdown, CSVs, technical specs, policy files), enforce role-based access control (RBAC), and perform high-precision queries with verifiable sentence-level citations and safe refusal guardrails.

### Core Problems Solved:
1. **Multi-Tenant & Role-Based Isolation:** Pre-filtered at the database query layer (`WHERE tenant_id = :tid AND allowed_roles && :user_roles`) before candidate retrieval.
2. **Exact + Semantic Hybrid Search:** Merges dense vector embeddings (pgvector HNSW) and lexical keyword matching (PostgreSQL `tsvector` BM25) using Reciprocal Rank Fusion (RRF, $k=60$), followed by a Cross-Encoder Reranker.
3. **Verifiable Sentence-Level Citations:** Generates strict Pydantic JSON with verifiable citations `[doc_id:page:chunk]`, validated against retrieved context chunks.
4. **Confidence-Gated Refusal:** Deterministically declines to answer ("Insufficient evidence in authorized documents") when context relevance is below threshold.
5. **Automated Quality Evaluation (CI/CD for RAG):** Automated benchmark test suite evaluating 50+ golden QA cases across 4 retrieval configurations (Dense Only, BM25 Only, Hybrid RRF, Hybrid + Reranker).

---

## 2. Architecture & Data Flow

```
[1. INGESTION PIPELINE (Async via Redis/Celery)]
Document Upload (tenant_id, allowed_roles)
      │
      ▼
Layout-Aware Parser (PDF tables, headers, page numbers)
      │
      ▼
Hierarchical Chunker (512 tokens, 15% overlap)
      ├──► Dense Embeddings (HuggingFace sentence-transformers 384-dim)
      └──► Sparse Lexical Tokens (PostgreSQL tsvector)
      │
      ▼
Transactional DB Storage (PostgreSQL + pgvector HNSW Index)

[2. RETRIEVAL & GENERATION PIPELINE (Sync < 1.2s)]
User Query + JWT Context (tenant_id, user_roles)
      │
      ▼
Pre-Filter Security Gate (tenant_id = :tid AND allowed_roles && :user_roles)
      ├──► Branch A: Dense Vector Search (Top-25)
      └──► Branch B: Sparse tsvector BM25 Search (Top-25)
      │
      ▼
Reciprocal Rank Fusion (RRF k=60) ──► Top-15 Candidates
      │
      ▼
Cross-Encoder Reranker ──► Top-5 Refined Candidates
      │
      ▼
Confidence Gate (max score >= threshold) ──[Fail]──► Safe Refusal Response
      │ [Pass]
      ▼
Constrained LLM Generation (Pydantic Structured JSON Output)
      │
      ▼
Citation Verifier (Validates each citation tag against Top-5 chunks)
      │
      ▼
Final Grounded Response with Source Quotes & Latency/Cost Metrics
```

---

## 3. Modular Architecture (AGENT.md Compliance)

Following the project's `AGENT.md` specifications:
- `backend/`
  - `core/`: Config, database engine, security/JWT utilities, logger
  - `auth/`: User authentication, JWT issuance, RBAC dependencies
  - `tenants/`: Tenant management, workspace isolation
  - `documents/`: Document tracking, metadata, chunk storage models & repositories
  - `ingestion/`: Layout-aware parsers, chunkers, embedding generators, Celery tasks
  - `retrieval/`: Dense vector search, sparse BM25 search, RRF fusion, Cross-Encoder reranker
  - `generation/`: Prompt templates, structured LLM generation, citation verifier
  - `evals/`: Evaluation runner, metric computations (Recall@5, MRR@5, Faithfulness)
- `frontend/`: React + Vite + TypeScript + Tailwind CSS dashboard
- `db/`: Migrations (Alembic), schema, seeds
- `deploy/`: Dockerfiles, Docker Compose, Nginx configurations
- `testing/`: Unit and integration test suites
- `evals/`: 50+ question golden dataset and comparative benchmark scripts

---

## 4. Verification & Success Criteria

1. Multi-tenant isolation verified with automated tests (Tenant A cannot retrieve Tenant B chunks under any query).
2. Exact keyword queries (e.g. error codes `E-4021`, specific clauses) correctly retrieved via BM25/RRF when dense-only search fails.
3. Every generated answer has verified citation tags mapping to valid retrieved chunks.
4. Out-of-scope adversarial questions trigger deterministic safe refusals.
5. All automated unit and integration tests pass cleanly.
