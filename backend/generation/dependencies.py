"""
FastAPI dependencies for generation service.
"""
from fastapi import Depends
from sqlalchemy.orm import Session
from backend.core.database import get_db
from backend.generation.service.generation_service import GenerationService


def get_generation_service(db: Session = Depends(get_db)) -> GenerationService:
    return GenerationService(db)
