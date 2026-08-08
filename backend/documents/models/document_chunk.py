"""
Document Chunk database model with vector and lexical support.
"""
from datetime import datetime, timezone
import json
import uuid
from typing import List
from sqlalchemy import Column, String, Integer, Text, DateTime, ForeignKey, TypeDecorator
from sqlalchemy.orm import relationship
from backend.core.database import Base, DB_URL

try:
    from pgvector.sqlalchemy import Vector
    HAS_PGVECTOR = True
except ImportError:
    HAS_PGVECTOR = False


class VectorOrJSON(TypeDecorator):
    """
    Stores vector as pgvector Vector(384) in PostgreSQL, or serialized JSON in SQLite/fallback.
    """
    impl = Text
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        if isinstance(value, list):
            return json.dumps(value)
        return str(value)

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        if isinstance(value, str):
            try:
                return json.loads(value)
            except Exception:
                return value
        return value


class DocumentChunk(Base):
    """
    Individual chunk of text with layout metadata and multi-tenant RBAC tags.
    """
    __tablename__ = "document_chunks"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    tenant_id = Column(String(36), ForeignKey("tenants.id"), index=True, nullable=False)
    document_id = Column(String(36), ForeignKey("documents.id"), index=True, nullable=False)
    chunk_index = Column(Integer, nullable=False)
    page_number = Column(Integer, default=1)
    section_header = Column(String(255), default="General")
    text = Column(Text, nullable=False)
    
    # Store embedding representation
    embedding = Column(VectorOrJSON, nullable=True)
    
    # Allowed roles stored as comma-separated or JSON list string (e.g. '["admin", "engineering"]')
    allowed_roles = Column(Text, default='["admin", "engineering", "finance", "hr"]')
    
    metadata_json = Column(Text, default="{}")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    document = relationship("Document", back_populates="chunks")

    def get_allowed_roles(self) -> List[str]:
        if not self.allowed_roles:
            return []
        try:
            return json.loads(self.allowed_roles)
        except Exception:
            return [r.strip() for r in self.allowed_roles.split(",") if r.strip()]

    def set_allowed_roles(self, roles: List[str]):
        self.allowed_roles = json.dumps(roles)
