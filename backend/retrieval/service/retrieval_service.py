"""
Hybrid retrieval service coordinating Dense, Sparse (BM25), RRF Fusion, and Cross-Encoder Reranking.
"""
import time
from typing import List, Optional
from sqlalchemy.orm import Session
from backend.core.config import settings
from backend.retrieval.repository.retrieval_repository import RetrievalRepository
from backend.retrieval.dense import DenseRetriever
from backend.retrieval.sparse_bm25 import BM25Retriever
from backend.retrieval.rrf import ReciprocalRankFusion
from backend.retrieval.reranker import CrossEncoderReranker
from backend.retrieval.schemas.retrieval import RetrievalResponse, RetrievalCandidate
from backend.ingestion.embedder import EmbeddingGenerator


class RetrievalService:
    """
    Two-stage retrieval pipeline:
    1. Pre-filter by tenant_id + user_role
    2. Wide Recall: Dense + BM25 merged via RRF
    3. High Precision: Cross-Encoder Reranker
    """
    def __init__(self, db: Session):
        self.repo = RetrievalRepository(db)
        self.bm25 = BM25Retriever()

    def retrieve(
        self,
        query: str,
        tenant_id: str,
        user_role: str,
        retrieval_mode: str = "production",
        top_k: int = 5
    ) -> RetrievalResponse:
        start_time = time.time()

        # Step 1: Pre-filter security gate
        authorized_chunks = self.repo.get_authorized_chunks(tenant_id, user_role)
        if not authorized_chunks:
            return RetrievalResponse(
                query=query,
                retrieval_mode=retrieval_mode,
                candidates=[],
                total_candidates_examined=0,
                execution_time_ms=round((time.time() - start_time) * 1000, 2)
            )

        candidates: List[RetrievalCandidate] = []

        # Mode A: Dense only
        if retrieval_mode == "dense":
            query_embedding = EmbeddingGenerator.generate_single(query)
            candidates = DenseRetriever.search(
                query_embedding=query_embedding,
                candidate_chunks=authorized_chunks,
                top_k=top_k
            )

        # Mode B: BM25 only
        elif retrieval_mode == "bm25":
            candidates = self.bm25.search(
                query=query,
                candidate_chunks=authorized_chunks,
                top_k=top_k
            )

        # Mode C: Hybrid (RRF) without reranker
        elif retrieval_mode == "hybrid":
            query_embedding = EmbeddingGenerator.generate_single(query)
            dense_top = DenseRetriever.search(query_embedding, authorized_chunks, top_k=settings.DENSE_TOP_K)
            sparse_top = self.bm25.search(query, authorized_chunks, top_k=settings.SPARSE_TOP_K)
            candidates = ReciprocalRankFusion.fuse(
                dense_results=dense_top,
                sparse_results=sparse_top,
                k=settings.RRF_K,
                top_k=top_k
            )

        # Mode D: Production Pipeline (Dense + BM25 -> RRF -> Cross-Encoder Reranker)
        else:
            query_embedding = EmbeddingGenerator.generate_single(query)
            dense_top = DenseRetriever.search(query_embedding, authorized_chunks, top_k=settings.DENSE_TOP_K)
            sparse_top = self.bm25.search(query, authorized_chunks, top_k=settings.SPARSE_TOP_K)

            # RRF Fusion Top-15
            fused = ReciprocalRankFusion.fuse(
                dense_results=dense_top,
                sparse_results=sparse_top,
                k=settings.RRF_K,
                top_k=settings.FUSED_TOP_K
            )

            # Cross-Encoder Reranker Top-5
            candidates = CrossEncoderReranker.rerank(
                query=query,
                candidates=fused,
                top_k=top_k
            )

        exec_time = round((time.time() - start_time) * 1000, 2)

        return RetrievalResponse(
            query=query,
            retrieval_mode=retrieval_mode,
            candidates=candidates,
            total_candidates_examined=len(authorized_chunks),
            execution_time_ms=exec_time
        )
