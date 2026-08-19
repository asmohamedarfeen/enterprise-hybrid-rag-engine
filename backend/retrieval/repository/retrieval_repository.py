"""
Retrieval repository executing pre-filtered queries with multi-tenant & RBAC isolation.
"""
from typing import List
from sqlalchemy.orm import Session
from backend.documents.models.document_chunk import DocumentChunk
from backend.documents.models.document import Document


class RetrievalRepository:
    """
    Enforces tenant and role boundaries at the database retrieval level.
    """
    def __init__(self, db: Session):
        self.db = db

    def get_authorized_chunks(
        self,
        tenant_id: str,
        user_role: str
    ) -> List[DocumentChunk]:
        """
        Pre-filters chunks by tenant_id. Chunks from other tenants are strictly excluded.
        If user_role is not 'admin', chunks are filtered so only chunks listing user_role are returned.
        """
        # Strict tenant isolation
        query = (
            self.db.query(DocumentChunk)
            .join(Document, DocumentChunk.document_id == Document.id)
            .filter(DocumentChunk.tenant_id == tenant_id)
            .filter(Document.status == "indexed")
        )
        all_chunks = query.all()

        # Admin can view all chunks within their tenant
        if user_role == "admin":
            return all_chunks

        # RBAC pre-filter for non-admin roles
        authorized_chunks = []
        for chunk in all_chunks:
            roles = chunk.get_allowed_roles()
            if not roles or user_role in roles:
                authorized_chunks.append(chunk)

        return authorized_chunks
