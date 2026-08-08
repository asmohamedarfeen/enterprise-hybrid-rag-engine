"""
Document database model.
"""
from datetime import datetime, timezone
import uuid
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from backend.core.database import Base


class Document(Base):
    """
    Metadata representation of an uploaded file within a tenant.
    """
    __tablename__ = "documents"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    tenant_id = Column(String(36), ForeignKey("tenants.id"), index=True, nullable=False)
    file_name = Column(String(255), nullable=False)
    file_type = Column(String(50), nullable=False)  # pdf, markdown, csv, txt
    file_size = Column(Integer, default=0)
    status = Column(String(50), default="uploaded", nullable=False)  # uploaded, processing, indexed, failed
    total_pages = Column(Integer, default=1)
    total_chunks = Column(Integer, default=0)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    chunks = relationship("DocumentChunk", back_populates="document", cascade="all, delete-orphan")
