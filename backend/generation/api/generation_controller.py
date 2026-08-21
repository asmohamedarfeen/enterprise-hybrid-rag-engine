"""
Generation and Q&A query endpoints.
"""
from fastapi import APIRouter, Depends
from backend.generation.schemas.generation import GenerateRequest, GenerateResponse
from backend.generation.service.generation_service import GenerationService
from backend.generation.dependencies import get_generation_service
from backend.auth.dependencies import get_current_user
from backend.auth.models.user import User

router = APIRouter()


@router.post("/query", response_model=GenerateResponse)
def query_knowledge_base(
    request: GenerateRequest,
    current_user: User = Depends(get_current_user),
    gen_service: GenerationService = Depends(get_generation_service)
):
    """
    Submits a query to the knowledge base:
    1. Pre-filtered retrieval by tenant and user role
    2. Hybrid Dense + BM25 + Cross-Encoder Reranking
    3. Grounded generation with sentence-level verifiable citations
    4. Hallucination guardrail & confidence-based refusal
    """
    return gen_service.generate_answer(
        query=request.query,
        tenant_id=current_user.tenant_id,
        user_role=current_user.role,
        retrieval_mode=request.retrieval_mode,
        top_k=request.top_k
    )
