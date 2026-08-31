"""
FastAPI dependency injection for authentication and role authorization.
Includes graceful fallback for tenant-scoped development requests.
"""
from typing import List, Optional
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from backend.core.database import get_db
from backend.core.security import decode_access_token
from backend.auth.models.user import User
from backend.auth.repository.user_repository import UserRepository
from backend.auth.service.auth_service import AuthService
from backend.tenants.models.tenant import Tenant

security_bearer = HTTPBearer(auto_error=False)


def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    return AuthService(db)


def get_current_user(
    request: Request,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_bearer),
    db: Session = Depends(get_db)
) -> User:
    """
    Decodes JWT token and retrieves authenticated user.
    Falls back to X-Tenant-Id and X-User-Role headers if provided.
    """
    user_repo = UserRepository(db)

    # 1. Bearer Token Auth
    if credentials and credentials.credentials:
        payload = decode_access_token(credentials.credentials)
        if payload:
            user_id = payload.get("sub")
            if user_id:
                user = user_repo.get_by_id(user_id)
                if user and user.is_active:
                    return user

    # 2. Tenant & Role Header Fallback (for direct UI / dev workspace requests)
    tenant_id = request.headers.get("x-tenant-id")
    user_role = request.headers.get("x-user-role", "admin")

    if tenant_id:
        tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
        if tenant:
            # Find matching user in this tenant
            user = db.query(User).filter(
                User.tenant_id == tenant_id,
                User.role == user_role,
                User.is_active == True
            ).first()
            if not user:
                # Find any user in this tenant
                user = db.query(User).filter(
                    User.tenant_id == tenant_id,
                    User.is_active == True
                ).first()
            if user:
                return user

    # If neither token nor valid tenant header provided
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication token is missing. Please select an active role or log in."
    )


def require_roles(allowed_roles: List[str]):
    """
    Decorator dependency enforcing that the authenticated user has one of the required roles.
    """
    def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role != "admin" and current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. User role '{current_user.role}' lacks permission."
            )
        return current_user

    return role_checker
