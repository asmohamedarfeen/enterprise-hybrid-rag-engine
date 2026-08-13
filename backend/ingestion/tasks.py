"""
Async ingestion task pipeline for processing, chunking, embedding, and indexing documents.
"""
from typing import List, Optional
import os
import json
from backend.core.database import SessionLocal
from backend.documents.models.document import Document
from backend.documents.models.document_chunk import DocumentChunk
from backend.documents.repository.document_repository import DocumentRepository
from backend.ingestion.parser import LayoutAwareParser
from backend.ingestion.chunker import HierarchicalChunker
from backend.ingestion.embedder import EmbeddingGenerator
from backend.ingestion.celery_app import celery_app


def execute_document_ingestion(
    document_id: str,
    file_bytes: bytes,
    file_name: str,
    tenant_id: str,
    allowed_roles: List[str]
) -> int:
    """
    Executes parsing, chunking, embedding generation, and atomic storage.
    Can be called synchronously or asynchronously via Celery.
    """
    db = SessionLocal()
    repo = DocumentRepository(db)

    try:
        repo.update_status(document_id, "processing")

        # 1. Layout-Aware Parsing
        sections = LayoutAwareParser.parse(file_bytes, file_name)
        total_pages = max([s.page_number for s in sections], default=1)

        # Update document page count
        doc = repo.get_document_by_id(document_id)
        if doc:
            doc.total_pages = total_pages
            db.commit()

        # 2. Hierarchical Chunker
        chunker = HierarchicalChunker()
        processed_chunks = chunker.chunk_sections(sections)

        if not processed_chunks:
            repo.update_status(document_id, "failed")
            return 0

        # 3. Dense Embedding Generation (batch)
        texts_to_embed = [pc.text for pc in processed_chunks]
        embeddings = EmbeddingGenerator.generate_embeddings(texts_to_embed)

        # 4. Create DocumentChunk models
        chunk_models: List[DocumentChunk] = []
        for idx, pc in enumerate(processed_chunks):
            embedding_val = embeddings[idx] if idx < len(embeddings) else None
            chunk = DocumentChunk(
                tenant_id=tenant_id,
                document_id=document_id,
                chunk_index=pc.chunk_index,
                page_number=pc.page_number,
                section_header=pc.section_header,
                text=pc.text,
                embedding=embedding_val,
                metadata_json=json.dumps({
                    "file_name": file_name,
                    "page_number": pc.page_number,
                    "section_header": pc.section_header,
                    "char_count": len(pc.text)
                })
            )
            chunk.set_allowed_roles(allowed_roles)
            chunk_models.append(chunk)

        # 5. Atomic Bulk Insert & Status Update
        repo.create_chunks_bulk(chunk_models)
        repo.update_status(document_id, "indexed", total_chunks=len(chunk_models))
        return len(chunk_models)

    except Exception as e:
        print(f"Error ingesting document {document_id}: {e}")
        repo.update_status(document_id, "failed")
        raise e
    finally:
        db.close()


@celery_app.task(name="ingestion.process_document_task")
def process_document_task(
    document_id: str,
    file_path: str,
    file_name: str,
    tenant_id: str,
    allowed_roles: List[str]
):
    """
    Celery worker task triggered asynchronously.
    """
    try:
        with open(file_path, "rb") as f:
            file_bytes = f.read()

        execute_document_ingestion(
            document_id=document_id,
            file_bytes=file_bytes,
            file_name=file_name,
            tenant_id=tenant_id,
            allowed_roles=allowed_roles
        )
        if os.path.exists(file_path):
            os.remove(file_path)
    except Exception as exc:
        print(f"Celery task failed for doc {document_id}: {exc}")
