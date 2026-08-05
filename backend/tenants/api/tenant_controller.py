"""
Tenant API endpoints.
"""
from typing import List
from fastapi import APIRouter, Depends, status
from backend.tenants.schemas.tenant import TenantCreate, TenantResponse
from backend.tenants.service.tenant_service import TenantService
from backend.tenants.dependencies import get_tenant_service

router = APIRouter()


@router.post("/", response_model=TenantResponse, status_code=status.HTTP_201_CREATED)
def create_tenant(
    tenant_in: TenantCreate,
    tenant_service: TenantService = Depends(get_tenant_service)
):
    """
    Creates a new organization tenant.
    """
    return tenant_service.create_tenant(tenant_in)


@router.get("/", response_model=List[TenantResponse])
def list_tenants(
    skip: int = 0,
    limit: int = 100,
    tenant_service: TenantService = Depends(get_tenant_service)
):
    """
    Lists all available tenants.
    """
    return tenant_service.list_tenants(skip=skip, limit=limit)


@router.get("/{tenant_id}", response_model=TenantResponse)
def get_tenant(
    tenant_id: str,
    tenant_service: TenantService = Depends(get_tenant_service)
):
    """
    Retrieves a tenant by ID.
    """
    return tenant_service.get_tenant(tenant_id)
