"""
Tenant repository for database operations.
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from backend.tenants.models.tenant import Tenant
from backend.tenants.schemas.tenant import TenantCreate


class TenantRepository:
    """
    Database queries for Tenants.
    """
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, tenant_id: str) -> Optional[Tenant]:
        """
        Retrieves tenant by unique ID.
        """
        return self.db.query(Tenant).filter(Tenant.id == tenant_id).first()

    def get_by_slug(self, slug: str) -> Optional[Tenant]:
        """
        Retrieves tenant by slug.
        """
        return self.db.query(Tenant).filter(Tenant.slug == slug).first()

    def list_all(self, skip: int = 0, limit: int = 100) -> List[Tenant]:
        """
        Lists tenants with pagination.
        """
        return self.db.query(Tenant).offset(skip).limit(limit).all()

    def create(self, tenant_in: TenantCreate) -> Tenant:
        """
        Inserts a new tenant.
        """
        tenant = Tenant(name=tenant_in.name, slug=tenant_in.slug)
        self.db.add(tenant)
        self.db.commit()
        self.db.refresh(tenant)
        return tenant
