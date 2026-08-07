"""
Authentication and user management business logic.
"""
from typing import Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from backend.auth.models.user import User
from backend.auth.repository.user_repository import UserRepository
from backend.auth.schemas.user import UserCreate, UserLogin, TokenResponse, UserResponse
from backend.core.security import hash_password, verify_password, create_access_token
from backend.tenants.repository.tenant_repository import TenantRepository


class AuthService:
    """
    Handles authentication, registration, and RBAC token generation.
    """
    def __init__(self, db: Session):
        self.user_repo = UserRepository(db)
        self.tenant_repo = TenantRepository(db)

    def register(self, user_in: UserCreate) -> UserResponse:
        """
        Registers a new user inside an existing tenant.
        """
        tenant = self.tenant_repo.get_by_id(user_in.tenant_id)
        if not tenant:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Tenant '{user_in.tenant_id}' does not exist."
            )

        existing = self.user_repo.get_by_email(user_in.email)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email is already registered."
            )

        hashed_pw = hash_password(user_in.password)
        user = self.user_repo.create(user_in, hashed_pw)
        return UserResponse.model_validate(user)

    def login(self, login_data: UserLogin) -> TokenResponse:
        """
        Validates credentials and returns signed JWT token.
        """
        user = self.user_repo.get_by_email(login_data.email)
        if not user or not verify_password(login_data.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password."
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is deactivated."
            )

        # Include tenant_id and role in JWT claims
        token_claims = {
            "sub": user.id,
            "email": user.email,
            "tenant_id": user.tenant_id,
            "role": user.role
        }
        token = create_access_token(token_claims)

        return TokenResponse(
            access_token=token,
            token_type="bearer",
            user=UserResponse.model_validate(user)
        )
