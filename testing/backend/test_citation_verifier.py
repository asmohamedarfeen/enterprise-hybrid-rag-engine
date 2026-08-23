"""
Unit tests for Citation Verifier validating against hallucinated citations and phantom quotes.
"""
import pytest
from backend.generation.schemas.generation import CitationItem
from backend.generation.citation_verifier import CitationVerifier
from backend.retrieval.schemas.retrieval import RetrievalCandidate


def test_valid_citation_verification():
    candidate = RetrievalCandidate(
        chunk_id="chunk-1234",
        document_id="doc-001",
        document_name="sla.md",
        page_number=1,
        section_header="Uptime",
        text="The enterprise tier guarantees 99.95% monthly API availability.",
        allowed_roles=["admin", "engineering"],
        score=0.95,
        retrieval_source="production"
    )

    answer = "The uptime target is 99.95% availability [c1]."
    citations = [
        CitationItem(
            citation_id="c1",
            chunk_id="chunk-1234",
            document_name="sla.md",
            page_number=1,
            quote="guarantees 99.95% monthly API availability."
        )
    ]

    verified_answer, verified_citations, is_grounded = CitationVerifier.verify(
        answer=answer,
        citations=citations,
        retrieved_candidates=[candidate]
    )

    assert is_grounded is True
    assert len(verified_citations) == 1
    assert "[c1]" in verified_answer


def test_hallucinated_chunk_id_rejection():
    candidate = RetrievalCandidate(
        chunk_id="chunk-real-111",
        document_id="doc-001",
        document_name="sla.md",
        page_number=1,
        section_header="Uptime",
        text="Uptime is 99.95%.",
        allowed_roles=["admin"],
        score=0.90,
        retrieval_source="production"
    )

    answer = "The uptime target is 99.95% [c1]."
    # Fabricated chunk ID not in candidates
    citations = [
        CitationItem(
            citation_id="c1",
            chunk_id="chunk-fake-999",
            document_name="sla.md",
            page_number=1,
            quote="Uptime is 99.95%."
        )
    ]

    verified_answer, verified_citations, is_grounded = CitationVerifier.verify(
        answer=answer,
        citations=citations,
        retrieved_candidates=[candidate]
    )

    assert is_grounded is False
    assert len(verified_citations) == 0
    # Phantom tag [c1] stripped from answer
    assert "[c1]" not in verified_answer


def test_hallucinated_quote_rejection():
    candidate = RetrievalCandidate(
        chunk_id="chunk-real-111",
        document_id="doc-001",
        document_name="sla.md",
        page_number=1,
        section_header="Uptime",
        text="Uptime is 99.95%.",
        allowed_roles=["admin"],
        score=0.90,
        retrieval_source="production"
    )

    answer = "The uptime target is 100% forever [c1]."
    # Chunk exists, but quote is fabricated
    citations = [
        CitationItem(
            citation_id="c1",
            chunk_id="chunk-real-111",
            document_name="sla.md",
            page_number=1,
            quote="This quote does not appear anywhere in the source document."
        )
    ]

    verified_answer, verified_citations, is_grounded = CitationVerifier.verify(
        answer=answer,
        citations=citations,
        retrieved_candidates=[candidate]
    )

    assert is_grounded is False
    assert len(verified_citations) == 0
    assert "[c1]" not in verified_answer
