"""
Pydantic schemas for retrieval engine.
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class RetrievalCandidate(BaseModel):
    chunk_id: str
    document_id: str
    document_name: str
    page_number: int
    section_header: str
    text: str
    allowed_roles: List[str]
    score: float
    retrieval_source: str  # "dense", "sparse_bm25", "rrf", "reranker"
    rank: Optional[int] = None


class QueryRequest(BaseModel):
    query: str = Field(..., example="What is the monthly uptime commitment under the SLA?")
    top_k: int = Field(default=5, ge=1, le=20)
    retrieval_mode: str = Field(default="production", example="production")  # "dense", "bm25", "hybrid", "production"
    similarity_threshold: Optional[float] = None


class RetrievalResponse(BaseModel):
    query: str
    retrieval_mode: str
    candidates: List[RetrievalCandidate]
    total_candidates_examined: int
    execution_time_ms: float
