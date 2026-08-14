"""
Document and Chunk repository for database queries.
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from backend.documents.models.document import Document
from backend.documents.models.document_chunk import DocumentChunk
from backend.documents.schemas.document import DocumentCreate


class DocumentRepository:
    """
    Data access layer for Documents and DocumentChunks.
    """
    def __init__(self, db: Session):
        self.db = db

    def get_document_by_id(self, document_id: str) -> Optional[Document]:
        return self.db.query(Document).filter(Document.id == document_id).first()

    def list_documents(self, tenant_id: str, skip: int = 0, limit: int = 100) -> List[Document]:
        return (
            self.db.query(Document)
            .filter(Document.tenant_id == tenant_id)
            .order_by(Document.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def create_document(self, doc_in: DocumentCreate) -> Document:
        doc = Document(
            tenant_id=doc_in.tenant_id,
            file_name=doc_in.file_name,
            file_type=doc_in.file_type,
            file_size=doc_in.file_size,
            total_pages=doc_in.total_pages,
            status="uploaded"
        )
        self.db.add(doc)
        self.db.commit()
        self.db.refresh(doc)
        return doc

    def update_status(self, document_id: str, status: str, total_chunks: Optional[int] = None) -> Optional[Document]:
        doc = self.get_document_by_id(document_id)
        if doc:
            doc.status = status
            if total_chunks is not None:
                doc.total_chunks = total_chunks
            self.db.commit()
            self.db.refresh(doc)
        return doc

    def delete_document(self, document_id: str) -> bool:
        doc = self.get_document_by_id(document_id)
        if not doc:
            return False
        self.db.delete(doc)
        self.db.commit()
        return True

    def create_chunks_bulk(self, chunks_data: List[DocumentChunk]) -> List[DocumentChunk]:
        self.db.add_all(chunks_data)
        self.db.commit()
        return chunks_data

    def list_chunks(self, document_id: str, skip: int = 0, limit: int = 100) -> List[DocumentChunk]:
        return (
            self.db.query(DocumentChunk)
            .filter(DocumentChunk.document_id == document_id)
            .order_by(DocumentChunk.chunk_index.asc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_all_tenant_chunks(self, tenant_id: str) -> List[DocumentChunk]:
        """
        Retrieves all chunks for a given tenant.
        """
        return (
            self.db.query(DocumentChunk)
            .filter(DocumentChunk.tenant_id == tenant_id)
            .all()
        )
