"""
Generation service coordinating retrieval, structured generation, confidence gating, and citation verification.
"""
import time
from sqlalchemy.orm import Session
from backend.core.config import settings
from backend.retrieval.service.retrieval_service import RetrievalService
from backend.generation.structured_llm import StructuredLLMClient
from backend.generation.citation_verifier import CitationVerifier
from backend.generation.schemas.generation import GenerateResponse, CitationItem


class GenerationService:
    """
    Coordinates grounded RAG generation and verifiable citation enforcement.
    """
    def __init__(self, db: Session):
        self.retrieval_service = RetrievalService(db)

    def generate_answer(
        self,
        query: str,
        tenant_id: str,
        user_role: str,
        retrieval_mode: str = "production",
        top_k: int = 5
    ) -> GenerateResponse:
        start_time = time.time()

        # Step 1: Run Hybrid Retrieval
        retrieval_res = self.retrieval_service.retrieve(
            query=query,
            tenant_id=tenant_id,
            user_role=user_role,
            retrieval_mode=retrieval_mode,
            top_k=top_k
        )

        candidates = retrieval_res.candidates

        # Step 2: Structured Grounded LLM Generation
        raw_output = StructuredLLMClient.generate_grounded_answer(
            query=query,
            candidates=candidates,
            confidence_threshold=settings.CONFIDENCE_THRESHOLD
        )

        answer_text = raw_output["answer"]
        raw_citations = [
            CitationItem(**c) if isinstance(c, dict) else c
            for c in raw_output["citations"]
        ]
        is_refusal = raw_output.get("refusal", False)
        confidence_score = raw_output.get("confidence_score", 0.0)

        # Step 3: Citation Verification Gate
        if not is_refusal:
            verified_answer, verified_citations, is_grounded = CitationVerifier.verify(
                answer=answer_text,
                citations=raw_citations,
                retrieved_candidates=candidates
            )
        else:
            verified_answer = answer_text
            verified_citations = []
            is_grounded = False

        exec_time = round((time.time() - start_time) * 1000, 2)

        return GenerateResponse(
            query=query,
            answer=verified_answer,
            citations=verified_citations,
            grounded=is_grounded,
            confidence_score=confidence_score,
            refusal=is_refusal,
            execution_time_ms=exec_time,
            retrieval_mode=retrieval_mode,
            retrieved_chunks_count=len(candidates)
        )
