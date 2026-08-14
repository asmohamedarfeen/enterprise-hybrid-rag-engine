"""
Document service managing lifecycle, storage, and chunk viewing.
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from backend.documents.models.document import Document
from backend.documents.models.document_chunk import DocumentChunk
from backend.documents.repository.document_repository import DocumentRepository
from backend.documents.schemas.document import DocumentResponse, DocumentChunkResponse


class DocumentService:
    """
    Business logic for document management.
    """
    def __init__(self, db: Session):
        self.repo = DocumentRepository(db)

    def get_document(self, document_id: str, tenant_id: str) -> Document:
        doc = self.repo.get_document_by_id(document_id)
        if not doc or doc.tenant_id != tenant_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Document '{document_id}' not found for tenant."
            )
        return doc

    def list_documents(self, tenant_id: str, skip: int = 0, limit: int = 100) -> List[DocumentResponse]:
        docs = self.repo.list_documents(tenant_id, skip=skip, limit=limit)
        return [DocumentResponse.model_validate(d) for d in docs]

    def list_chunks(self, document_id: str, tenant_id: str, skip: int = 0, limit: int = 100) -> List[DocumentChunkResponse]:
        doc = self.get_document(document_id, tenant_id)
        chunks = self.repo.list_chunks(doc.id, skip=skip, limit=limit)
        results = []
        for c in chunks:
            results.append(DocumentChunkResponse(
                id=c.id,
                document_id=c.document_id,
                tenant_id=c.tenant_id,
                chunk_index=c.chunk_index,
                page_number=c.page_number,
                section_header=c.section_header,
                text=c.text,
                allowed_roles=c.get_allowed_roles(),
                created_at=c.created_at
            ))
        return results

    def delete_document(self, document_id: str, tenant_id: str) -> bool:
        doc = self.get_document(document_id, tenant_id)
        return self.repo.delete_document(doc.id)
