"""
Retrieval API endpoints.
"""
from fastapi import APIRouter, Depends
from backend.retrieval.schemas.retrieval import QueryRequest, RetrievalResponse
from backend.retrieval.service.retrieval_service import RetrievalService
from backend.retrieval.dependencies import get_retrieval_service
from backend.auth.dependencies import get_current_user
from backend.auth.models.user import User

router = APIRouter()


@router.post("/search", response_model=RetrievalResponse)
def search_chunks(
    request: QueryRequest,
    current_user: User = Depends(get_current_user),
    retrieval_service: RetrievalService = Depends(get_retrieval_service)
):
    """
    Executes hybrid retrieval enforcing pre-filtered multi-tenant and role boundaries.
    """
    return retrieval_service.retrieve(
        query=request.query,
        tenant_id=current_user.tenant_id,
        user_role=current_user.role,
        retrieval_mode=request.retrieval_mode,
        top_k=request.top_k
    )
