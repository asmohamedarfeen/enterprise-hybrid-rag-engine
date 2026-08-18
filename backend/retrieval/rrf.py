"""
Reciprocal Rank Fusion (RRF) algorithm for fusing dense and sparse ranking lists.
Formula: RRF_score(d) = sum_{source} 1 / (k + rank_source(d))
"""
from typing import List, Dict
from backend.retrieval.schemas.retrieval import RetrievalCandidate


class ReciprocalRankFusion:
    """
    Fuses rankings from different retrieval channels on scale-invariant rank positions.
    """

    @staticmethod
    def fuse(
        dense_results: List[RetrievalCandidate],
        sparse_results: List[RetrievalCandidate],
        k: int = 60,
        top_k: int = 15
    ) -> List[RetrievalCandidate]:
        scores: Dict[str, float] = {}
        candidate_map: Dict[str, RetrievalCandidate] = {}

        # 1. Accumulate dense ranks
        for rank_idx, candidate in enumerate(dense_results):
            cid = candidate.chunk_id
            candidate_map[cid] = candidate
            scores[cid] = scores.get(cid, 0.0) + (1.0 / (k + (rank_idx + 1)))

        # 2. Accumulate sparse ranks
        for rank_idx, candidate in enumerate(sparse_results):
            cid = candidate.chunk_id
            if cid not in candidate_map:
                candidate_map[cid] = candidate
            scores[cid] = scores.get(cid, 0.0) + (1.0 / (k + (rank_idx + 1)))

        # 3. Sort by fused RRF score
        sorted_cids = sorted(scores.keys(), key=lambda x: scores[x], reverse=True)
        top_cids = sorted_cids[:top_k]

        fused_candidates: List[RetrievalCandidate] = []
        for rank_idx, cid in enumerate(top_cids):
            original = candidate_map[cid]
            fused = RetrievalCandidate(
                chunk_id=original.chunk_id,
                document_id=original.document_id,
                document_name=original.document_name,
                page_number=original.page_number,
                section_header=original.section_header,
                text=original.text,
                allowed_roles=original.allowed_roles,
                score=round(scores[cid], 5),
                retrieval_source="rrf",
                rank=rank_idx + 1
            )
            fused_candidates.append(fused)

        return fused_candidates
