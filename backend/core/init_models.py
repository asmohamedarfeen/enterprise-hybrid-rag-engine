"""
Ensures all SQLAlchemy models are imported and registered on Base.metadata.
"""
from backend.core.database import Base
from backend.tenants.models.tenant import Tenant
from backend.auth.models.user import User
from backend.documents.models.document import Document
from backend.documents.models.document_chunk import DocumentChunk

__all__ = ["Base", "Tenant", "User", "Document", "DocumentChunk"]
