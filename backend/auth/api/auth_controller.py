"""
Authentication endpoints.
"""
from fastapi import APIRouter, Depends, status
from backend.auth.schemas.user import UserCreate, UserLogin, TokenResponse, UserResponse
from backend.auth.service.auth_service import AuthService
from backend.auth.dependencies import get_auth_service, get_current_user
from backend.auth.models.user import User

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(
    user_in: UserCreate,
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    Registers a new tenant user with a assigned RBAC role.
    """
    return auth_service.register(user_in)


@router.post("/login", response_model=TokenResponse)
def login(
    login_data: UserLogin,
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    Authenticates user and returns JWT access token with tenant_id and role.
    """
    return auth_service.login(login_data)


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    """
    Returns current authenticated user details.
    """
    return UserResponse.model_validate(current_user)
