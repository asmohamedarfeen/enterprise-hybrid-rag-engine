"""
Pydantic schemas for Grounded Generation and Citations.
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class CitationItem(BaseModel):
    citation_id: str = Field(..., example="c1")
    chunk_id: str
    document_name: str
    page_number: int
    quote: str


class GenerateRequest(BaseModel):
    query: str = Field(..., example="What is the monthly API availability guarantee?")
    retrieval_mode: str = Field(default="production", example="production")
    top_k: int = Field(default=5, ge=1, le=10)


class GenerateResponse(BaseModel):
    query: str
    answer: str
    citations: List[CitationItem]
    grounded: bool
    confidence_score: float
    refusal: bool
    execution_time_ms: float
    retrieval_mode: str
    retrieved_chunks_count: int
