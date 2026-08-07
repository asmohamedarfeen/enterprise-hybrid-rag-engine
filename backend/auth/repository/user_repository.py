"""
User repository for persistence operations.
"""
from typing import Optional, List
from sqlalchemy.orm import Session
from backend.auth.models.user import User
from backend.auth.schemas.user import UserCreate


class UserRepository:
    """
    Database queries for User entity.
    """
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, user_id: str) -> Optional[User]:
        return self.db.query(User).filter(User.id == user_id).first()

    def get_by_email(self, email: str) -> Optional[User]:
        return self.db.query(User).filter(User.email == email).first()

    def list_by_tenant(self, tenant_id: str) -> List[User]:
        return self.db.query(User).filter(User.tenant_id == tenant_id).all()

    def create(self, user_in: UserCreate, hashed_password: str) -> User:
        user = User(
            email=user_in.email,
            hashed_password=hashed_password,
            full_name=user_in.full_name,
            role=user_in.role,
            tenant_id=user_in.tenant_id
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user
