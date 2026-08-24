"""
Evaluation service for running and retrieving benchmark suites.
"""
import os
import json
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from evals.evaluator import BenchmarkEvaluator
from backend.evals.schemas.evals import MetricRecord


class EvalsService:
    """
    Manages automated evaluation execution and metric reports.
    """
    def __init__(self, db: Session):
        self.db = db
        self.evaluator = BenchmarkEvaluator(db)

    def run_benchmark(self, sample_size: int = 50) -> List[MetricRecord]:
        results = self.evaluator.run_full_suite(sample_size=sample_size)
        # Cache results to disk
        out_path = "evals/results/benchmark_results.json"
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with open(out_path, "w") as f:
            json.dump(results, f, indent=2)
        return [MetricRecord(**r) for r in results]

    def get_latest_benchmark(self) -> List[MetricRecord]:
        path = "evals/results/benchmark_results.json"
        if os.path.exists(path):
            with open(path, "r") as f:
                data = json.load(f)
                return [MetricRecord(**r) for r in data]
        return self.run_benchmark(sample_size=15)
