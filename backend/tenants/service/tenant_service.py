"""
Tenant business logic service.
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from backend.tenants.models.tenant import Tenant
from backend.tenants.repository.tenant_repository import TenantRepository
from backend.tenants.schemas.tenant import TenantCreate


class TenantService:
    """
    Business logic for Tenant operations.
    """
    def __init__(self, db: Session):
        self.repository = TenantRepository(db)

    def create_tenant(self, tenant_in: TenantCreate) -> Tenant:
        """
        Creates a new tenant ensuring unique slug.
        """
        existing = self.repository.get_by_slug(tenant_in.slug)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Tenant with slug '{tenant_in.slug}' already exists."
            )
        return self.repository.create(tenant_in)

    def get_tenant(self, tenant_id: str) -> Tenant:
        """
        Fetches tenant or raises 404.
        """
        tenant = self.repository.get_by_id(tenant_id)
        if not tenant:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Tenant '{tenant_id}' not found."
            )
        return tenant

    def list_tenants(self, skip: int = 0, limit: int = 100) -> List[Tenant]:
        """
        Lists all active tenants.
        """
        return self.repository.list_all(skip=skip, limit=limit)
