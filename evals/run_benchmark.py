"""
Benchmark CLI runner generating comparative Markdown reports.
"""
import os
import json
import backend.core.init_models
from backend.core.database import SessionLocal, Base, engine
from backend.documents.repository.document_repository import DocumentRepository
from backend.documents.schemas.document import DocumentCreate
from backend.ingestion.tasks import execute_document_ingestion
from backend.tenants.models.tenant import Tenant
from evals.evaluator import BenchmarkEvaluator


def seed_eval_knowledge_base():
    """
    Ingests comprehensive enterprise technical and policy documents for benchmark evaluation.
    """
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        tenant_id = "tenant-acme-uuid-001"
        tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
        if not tenant:
            db.add(Tenant(id=tenant_id, name="Acme Corp", slug="acme"))
            db.commit()

        repo = DocumentRepository(db)

        # Check if already seeded
        existing = repo.list_documents(tenant_id)
        if len(existing) >= 2:
            return

        # Document 1: Enterprise SLA & Support Policy
        sla_content = b"""# Enterprise SLA and Incident Response Specification

## 1. Availability and Uptime Guarantees
The enterprise tier guarantees 99.95% monthly API availability across all production endpoints.
Any unplanned service disruption exceeding 0.05% triggers a mandatory service credit of 10% on the monthly billing cycle.
If outages persist beyond 4 consecutive hours, SLA Clause 4.2b takes effect, allowing penalty waivers and direct executive escalation.

## 2. Technical Support Escalation Matrix
Tier 3 engineers respond within 15 minutes to critical Sev-1 incidents.
For Sev-2 non-critical incidents, the guaranteed response window is up to 2 hours.
All billing and invoice inquiries must be directed to finance-team@example.com.

## 3. Rate Limits and Network Controls
Under Section 9.1a, incoming document streams must not exceed the maximum payload size of 25MB per document stream.
Requests exceeding rate quotas return HTTP 429 with a Retry-After header interval set to 60 seconds.
"""
        doc1 = repo.create_document(DocumentCreate(
            tenant_id=tenant_id,
            file_name="enterprise_sla_spec.md",
            file_type="md",
            file_size=len(sla_content),
            total_pages=2
        ))
        execute_document_ingestion(
            document_id=doc1.id,
            file_bytes=sla_content,
            file_name="enterprise_sla_spec.md",
            tenant_id=tenant_id,
            allowed_roles=["admin", "engineering", "finance", "hr"]
        )

        # Document 2: Engineering Architecture & Error Remediation Manual
        arch_content = b"""# Systems Architecture & Incident Remediation Handbook

## 1. Diagnostic Codes & Remediation
Error Code E-4021 indicates an authentication token cache desynchronization. Remediation requires restarting the auth gateway daemon and flushing the Redis token cache.
Error Code E-8812 signals database connection pool exhaustion on replica nodes; resolve by scaling pool overflow limits.
The diagnostic error ERR-VECTOR-TIMEOUT is triggered when HNSW vector similarity search exceeds the 250ms query deadline.

## 2. Security Mitigation Protocols
Security advisory CVE-2024-8190 is mitigated in the network proxy layer by enabling strict TLS 1.3 mutual handshake validation.
Authorization failure events are tagged with the log prefix [AUTH-RBAC-DENIED].
Passwords in security.py are hashed using SHA-256 with salt prefix.

## 3. Retrieval Architecture Constants
The primary table storing chunk vectors is document_chunks.
The full-text lexical search utilizes PostgreSQL GIN index named idx_chunks_tsv.
The BM25 term frequency saturation parameter RAG_BM25_K1 is set to 1.5.
The Reciprocal Rank Fusion constant RRF_CONSTANT_K is calibrated to 60.
The default Postgres connection port in docker compose is Port 5432.
"""
        doc2 = repo.create_document(DocumentCreate(
            tenant_id=tenant_id,
            file_name="architecture_runbook.md",
            file_type="md",
            file_size=len(arch_content),
            total_pages=2
        ))
        execute_document_ingestion(
            document_id=doc2.id,
            file_bytes=arch_content,
            file_name="architecture_runbook.md",
            tenant_id=tenant_id,
            allowed_roles=["admin", "engineering"]
        )

        print("Evaluation knowledge base seeded successfully.")
    finally:
        db.close()


def generate_benchmark_report():
    print("Seeding evaluation knowledge base...")
    seed_eval_knowledge_base()

    db = SessionLocal()
    try:
        evaluator = BenchmarkEvaluator(db)
        print("Running full benchmark suite across all 4 retrieval configurations...")
        results = evaluator.run_full_suite(sample_size=50)

        # Build Markdown Table
        md_table = """# Automated RAG Retrieval & Evaluation Benchmark

| Retrieval Pipeline Mode | Recall@5 | MRR@5 | Refusal Accuracy | P50 Latency (ms) | P95 Latency (ms) | Cost / 1k Queries |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
"""
        for r in results:
            mode_name = {
                "dense": "1. Dense Vector Search Only (Baseline)",
                "bm25": "2. BM25 Keyword Search Only (Lexical)",
                "hybrid": "3. Hybrid (Dense + BM25 RRF)",
                "production": "4. Production (Hybrid + Cross-Encoder Reranker)"
            }.get(r["retrieval_mode"], r["retrieval_mode"])

            md_table += f"| **{mode_name}** | {r['recall_at_5'] * 100:.1f}% | {r['mrr_at_5']:.3f} | {r['refusal_accuracy'] * 100:.1f}% | {r['p50_latency_ms']:.1f}ms | {r['p95_latency_ms']:.1f}ms | ${r['cost_per_1k_queries_usd']:.2f} |\n"

        output_path = "evals/results/benchmark_report.md"
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w") as f:
            f.write(md_table)

        json_path = "evals/results/benchmark_results.json"
        with open(json_path, "w") as f:
            json.dump(results, f, indent=2)

        print("\n" + md_table)
        print(f"Benchmark results saved to {output_path} and {json_path}")
    finally:
        db.close()


if __name__ == "__main__":
    generate_benchmark_report()
