"""
Tenant dependencies for FastAPI dependency injection.
"""
from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session
from backend.core.database import get_db
from backend.tenants.service.tenant_service import TenantService
from backend.tenants.models.tenant import Tenant


def get_tenant_service(db: Session = Depends(get_db)) -> TenantService:
    """
    Dependency injection for TenantService.
    """
    return TenantService(db)


def get_current_tenant(
    x_tenant_id: str = Header(..., description="Tenant UUID header"),
    tenant_service: TenantService = Depends(get_tenant_service)
) -> Tenant:
    """
    Extracts and validates tenant from request headers.
    """
    return tenant_service.get_tenant(x_tenant_id)
