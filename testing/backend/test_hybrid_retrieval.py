"""
Unit tests for Dense, BM25, and Reciprocal Rank Fusion algorithms.
"""
import pytest
from backend.retrieval.dense import DenseRetriever
from backend.retrieval.sparse_bm25 import BM25Retriever
from backend.retrieval.rrf import ReciprocalRankFusion
from backend.retrieval.schemas.retrieval import RetrievalCandidate


def test_rrf_combines_ranks_correctly():
    # Candidate 1: 1st in dense, 2nd in sparse
    c1 = RetrievalCandidate(
        chunk_id="cid-1",
        document_id="doc-1",
        document_name="file1.md",
        page_number=1,
        section_header="Sec1",
        text="Sample text 1",
        allowed_roles=["admin"],
        score=0.9,
        retrieval_source="dense"
    )
    # Candidate 2: 2nd in dense, 1st in sparse
    c2 = RetrievalCandidate(
        chunk_id="cid-2",
        document_id="doc-1",
        document_name="file1.md",
        page_number=1,
        section_header="Sec2",
        text="Sample text 2",
        allowed_roles=["admin"],
        score=0.8,
        retrieval_source="dense"
    )

    dense_list = [c1, c2]
    sparse_list = [c2, c1]

    fused = ReciprocalRankFusion.fuse(dense_list, sparse_list, k=60, top_k=2)

    # Both have identical ranks (1st and 2nd across both): 1/(60+1) + 1/(60+2)
    assert len(fused) == 2
    assert fused[0].chunk_id in ["cid-1", "cid-2"]
    assert fused[0].score > 0.03
