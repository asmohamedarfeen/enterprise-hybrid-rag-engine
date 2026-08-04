"""
Tenant database model.
"""
from datetime import datetime, timezone
import uuid
from sqlalchemy import Column, String, DateTime
from backend.core.database import Base


class Tenant(Base):
    """
    Tenant entity for multi-tenant data isolation.
    """
    __tablename__ = "tenants"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    slug = Column(String(100), unique=True, index=True, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
