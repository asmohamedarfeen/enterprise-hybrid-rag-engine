"""
FastAPI dependencies for documents.
"""
from fastapi import Depends
from sqlalchemy.orm import Session
from backend.core.database import get_db
from backend.documents.service.document_service import DocumentService


def get_document_service(db: Session = Depends(get_db)) -> DocumentService:
    return DocumentService(db)
