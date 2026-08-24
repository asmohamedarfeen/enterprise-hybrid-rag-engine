"""
Evals API endpoints.
"""
from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.core.database import get_db
from backend.evals.schemas.evals import MetricRecord, BenchmarkSuiteResponse
from backend.evals.service.evals_service import EvalsService
from backend.auth.dependencies import get_current_user
from backend.auth.models.user import User

router = APIRouter()


@router.post("/run", response_model=BenchmarkSuiteResponse)
def run_evaluation(
    sample_size: int = 25,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Triggers automated benchmark suite comparing all 4 retrieval configurations.
    """
    service = EvalsService(db)
    records = service.run_benchmark(sample_size=sample_size)
    return BenchmarkSuiteResponse(status="completed", results=records)


@router.get("/latest", response_model=List[MetricRecord])
def get_latest_evaluation(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Returns latest benchmark metrics (Recall@5, MRR@5, Refusal Accuracy, Latencies).
    """
    service = EvalsService(db)
    return service.get_latest_benchmark()
