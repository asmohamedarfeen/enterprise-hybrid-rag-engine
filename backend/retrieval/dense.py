"""
Dense vector retrieval candidate search with cosine similarity.
"""
from typing import List, Tuple
import numpy as np
from backend.documents.models.document_chunk import DocumentChunk
from backend.retrieval.schemas.retrieval import RetrievalCandidate


class DenseRetriever:
    """
    Computes cosine similarity between query embedding and pre-filtered document chunk embeddings.
    """

    @staticmethod
    def search(
        query_embedding: List[float],
        candidate_chunks: List[DocumentChunk],
        top_k: int = 25
    ) -> List[RetrievalCandidate]:
        if not candidate_chunks or not query_embedding:
            return []

        q_vec = np.array(query_embedding, dtype=np.float32)
        q_norm = np.linalg.norm(q_vec)
        if q_norm == 0:
            return []
        q_vec = q_vec / q_norm

        scored_candidates: List[Tuple[float, DocumentChunk]] = []

        for chunk in candidate_chunks:
            if not chunk.embedding:
                continue

            try:
                # If stored as JSON string or list
                emb_list = chunk.embedding
                if isinstance(emb_list, str):
                    import json
                    emb_list = json.loads(emb_list)

                c_vec = np.array(emb_list, dtype=np.float32)
                c_norm = np.linalg.norm(c_vec)
                if c_norm > 0:
                    c_vec = c_vec / c_norm
                    score = float(np.dot(q_vec, c_vec))
                else:
                    score = 0.0

                scored_candidates.append((score, chunk))
            except Exception as e:
                continue

        # Sort descending by cosine similarity score
        scored_candidates.sort(key=lambda x: x[0], reverse=True)
        top_slice = scored_candidates[:top_k]

        results = []
        for rank, (score, chunk) in enumerate(top_slice):
            results.append(RetrievalCandidate(
                chunk_id=chunk.id,
                document_id=chunk.document_id,
                document_name=chunk.document.file_name if chunk.document else "Document",
                page_number=chunk.page_number,
                section_header=chunk.section_header,
                text=chunk.text,
                allowed_roles=chunk.get_allowed_roles(),
                score=round(score, 4),
                retrieval_source="dense",
                rank=rank + 1
            ))

        return results
