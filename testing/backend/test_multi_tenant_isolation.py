"""
Integration test asserting strict Multi-Tenant and RBAC isolation.
Tenant A can NEVER retrieve chunks from Tenant B under any query.
HR role can NEVER retrieve chunks marked for Engineering or Finance only.
"""
import pytest
import backend.core.init_models
from backend.core.database import SessionLocal, Base, engine
from backend.tenants.models.tenant import Tenant
from backend.documents.repository.document_repository import DocumentRepository
from backend.documents.schemas.document import DocumentCreate
from backend.ingestion.tasks import execute_document_ingestion
from backend.retrieval.service.retrieval_service import RetrievalService


@pytest.fixture(scope="module")
def db_session():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # Ensure Tenant A (Acme) and Tenant B (Globex) exist
    if not db.query(Tenant).filter(Tenant.id == "tenant-acme-uuid-001").first():
        db.add(Tenant(id="tenant-acme-uuid-001", name="Acme Corp", slug="acme"))
    if not db.query(Tenant).filter(Tenant.id == "tenant-globex-uuid-002").first():
        db.add(Tenant(id="tenant-globex-uuid-002", name="Globex Industries", slug="globex"))
    db.commit()

    repo = DocumentRepository(db)

    # Ingest confidential engineering doc into Acme
    acme_content = b"ACME CONFIDENTIAL: Quantum engine frequency is calibrated to 432.8 MHz."
    doc_acme = repo.create_document(DocumentCreate(
        tenant_id="tenant-acme-uuid-001",
        file_name="acme_quantum.txt",
        file_type="txt",
        file_size=len(acme_content),
        total_pages=1
    ))
    execute_document_ingestion(
        document_id=doc_acme.id,
        file_bytes=acme_content,
        file_name="acme_quantum.txt",
        tenant_id="tenant-acme-uuid-001",
        allowed_roles=["admin", "engineering"]
    )

    # Ingest confidential Globex doc into Globex
    globex_content = b"GLOBEX SECRET: Project Zeus budget is strictly allocated at $85,000,000."
    doc_globex = repo.create_document(DocumentCreate(
        tenant_id="tenant-globex-uuid-002",
        file_name="globex_zeus.txt",
        file_type="txt",
        file_size=len(globex_content),
        total_pages=1
    ))
    execute_document_ingestion(
        document_id=doc_globex.id,
        file_bytes=globex_content,
        file_name="globex_zeus.txt",
        tenant_id="tenant-globex-uuid-002",
        allowed_roles=["admin", "finance"]
    )

    yield db
    db.close()


def test_cross_tenant_isolation(db_session):
    retrieval_service = RetrievalService(db_session)

    # Globex user queries specifically for Acme's secret "Quantum engine frequency"
    globex_query_res = retrieval_service.retrieve(
        query="What is the Quantum engine frequency?",
        tenant_id="tenant-globex-uuid-002",
        user_role="admin",
        retrieval_mode="production"
    )

    # Under no circumstances should Globex get Acme's document
    for candidate in globex_query_res.candidates:
        assert "Quantum engine" not in candidate.text
        assert candidate.document_name != "acme_quantum.txt"

    # Conversely, Acme user queries for Globex's "Project Zeus budget"
    acme_query_res = retrieval_service.retrieve(
        query="What is the Project Zeus budget?",
        tenant_id="tenant-acme-uuid-001",
        user_role="admin",
        retrieval_mode="production"
    )

    for candidate in acme_query_res.candidates:
        assert "Project Zeus" not in candidate.text
        assert candidate.document_name != "globex_zeus.txt"


def test_rbac_role_isolation_within_tenant(db_session):
    retrieval_service = RetrievalService(db_session)

    # Acme user with 'hr' role queries for Acme's engineering secret
    hr_res = retrieval_service.retrieve(
        query="What is the Quantum engine frequency?",
        tenant_id="tenant-acme-uuid-001",
        user_role="hr",
        retrieval_mode="production"
    )

    # HR role lacks 'engineering' permission: must NEVER retrieve acme_quantum.txt
    for candidate in hr_res.candidates:
        assert "Quantum engine frequency" not in candidate.text
        assert candidate.document_name != "acme_quantum.txt"

    # Acme user with 'engineering' role queries for Acme's engineering secret
    eng_res = retrieval_service.retrieve(
        query="What is the Quantum engine frequency?",
        tenant_id="tenant-acme-uuid-001",
        user_role="engineering",
        retrieval_mode="production"
    )

    # Engineering role is authorized and retrieves the chunk
    assert len(eng_res.candidates) > 0
    top_candidate = eng_res.candidates[0]
    assert "Quantum engine frequency" in top_candidate.text
    assert top_candidate.document_name == "acme_quantum.txt"
