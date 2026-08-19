"""
Cross-Encoder reranker evaluating query and candidate chunk jointly.
Refines top fused candidates to top 5 high-precision passages.
"""
from typing import List, Tuple
import numpy as np
from backend.core.config import settings
from backend.retrieval.schemas.retrieval import RetrievalCandidate

_reranker_instance = None


def get_cross_encoder():
    """
    Lazy loader for Cross-Encoder model.
    """
    global _reranker_instance
    if _reranker_instance is None:
        try:
            from sentence_transformers import CrossEncoder
            _reranker_instance = CrossEncoder(settings.RERANKER_MODEL_NAME)
        except Exception as e:
            print(f"Notice: Using fallback heuristic cross-encoder reranker: {e}")
            _reranker_instance = "fallback"
    return _reranker_instance


class CrossEncoderReranker:
    """
    Scores (query, chunk) pairs using cross-attention or semantic heuristic.
    """

    @classmethod
    def rerank(
        cls,
        query: str,
        candidates: List[RetrievalCandidate],
        top_k: int = 5
    ) -> List[RetrievalCandidate]:
        if not candidates:
            return []

        model = get_cross_encoder()
        scored_pairs: List[Tuple[float, RetrievalCandidate]] = []

        if model != "fallback":
            try:
                pairs = [(query, c.text) for c in candidates]
                scores = model.predict(pairs)
                # Sigmoid normalization if logits
                for idx, c in enumerate(candidates):
                    raw_score = float(scores[idx])
                    # Normalize score to 0..1 range
                    norm_score = 1.0 / (1.0 + np.exp(-raw_score)) if raw_score < 10 else 1.0
                    scored_pairs.append((norm_score, c))
            except Exception as ex:
                print(f"Cross-encoder error: {ex}, falling back to semantic word-overlap scorer.")
                scored_pairs = []

        if not scored_pairs:
            # Fallback heuristic joint scorer: exact match bonus + query token coverage
            q_terms = set(query.lower().split())
            for c in candidates:
                c_text = c.text.lower()
                # Term coverage
                matches = sum(1 for term in q_terms if term in c_text)
                coverage = matches / max(len(q_terms), 1)
                # Exact phrase bonus
                phrase_bonus = 0.3 if query.lower() in c_text else 0.0
                combined_score = min(coverage * 0.7 + phrase_bonus + (c.score * 0.2), 1.0)
                scored_pairs.append((combined_score, c))

        scored_pairs.sort(key=lambda x: x[0], reverse=True)
        top_reranked = scored_pairs[:top_k]

        results = []
        for rank_idx, (score, c) in enumerate(top_reranked):
            results.append(RetrievalCandidate(
                chunk_id=c.chunk_id,
                document_id=c.document_id,
                document_name=c.document_name,
                page_number=c.page_number,
                section_header=c.section_header,
                text=c.text,
                allowed_roles=c.allowed_roles,
                score=round(score, 4),
                retrieval_source="reranker",
                rank=rank_idx + 1
            ))

        return results
