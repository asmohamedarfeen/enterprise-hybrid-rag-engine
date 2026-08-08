"""
Pydantic schemas for Documents and Chunks.
"""
from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class DocumentBase(BaseModel):
    file_name: str
    file_type: str
    file_size: int = 0
    total_pages: int = 1


class DocumentCreate(DocumentBase):
    tenant_id: str


class DocumentResponse(DocumentBase):
    id: str
    tenant_id: str
    status: str
    total_chunks: int
    created_at: datetime

    class Config:
        from_attributes = True


class DocumentChunkResponse(BaseModel):
    id: str
    document_id: str
    tenant_id: str
    chunk_index: int
    page_number: int
    section_header: str
    text: str
    allowed_roles: List[str]
    created_at: datetime

    class Config:
        from_attributes = True


class DocumentUploadResponse(BaseModel):
    document_id: str
    file_name: str
    status: str
    message: str
    chunks_created: int = 0
