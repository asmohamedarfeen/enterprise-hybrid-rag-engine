"""
Pydantic schemas for Evals module.
"""
from typing import List, Optional
from pydantic import BaseModel


class MetricRecord(BaseModel):
    retrieval_mode: str
    total_evaluated: int
    recall_at_5: float
    mrr_at_5: float
    refusal_accuracy: float
    p50_latency_ms: float
    p95_latency_ms: float
    cost_per_1k_queries_usd: float


class BenchmarkSuiteResponse(BaseModel):
    status: str
    results: List[MetricRecord]
