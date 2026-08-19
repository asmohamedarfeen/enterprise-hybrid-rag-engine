"""
FastAPI dependency injection for RetrievalService.
"""
from fastapi import Depends
from sqlalchemy.orm import Session
from backend.core.database import get_db
from backend.retrieval.service.retrieval_service import RetrievalService


def get_retrieval_service(db: Session = Depends(get_db)) -> RetrievalService:
    return RetrievalService(db)
