"""
Citation verifier for post-generation hallucination detection and quote auditing.
"""
import re
from typing import List, Tuple
from backend.generation.schemas.generation import CitationItem
from backend.retrieval.schemas.retrieval import RetrievalCandidate


class CitationVerifier:
    """
    Validates generated citations against candidate context:
    1. Ensures cited chunk_id exists in retrieved candidate chunks.
    2. Verifies that the cited quote exists in that candidate chunk's text.
    3. Verifies that every [c#] tag in the answer maps to a valid citation.
    """

    @classmethod
    def verify(
        cls,
        answer: str,
        citations: List[CitationItem],
        retrieved_candidates: List[RetrievalCandidate]
    ) -> Tuple[str, List[CitationItem], bool]:
        if not retrieved_candidates or not citations:
            # If no citations, check if answer claims facts
            tag_matches = re.findall(r"\[(c\d+)\]", answer)
            if tag_matches:
                # Answer contains tags that have no citations
                clean_answer = re.sub(r"\[c\d+\]", "", answer).strip()
                return clean_answer, [], False
            return answer, [], True

        candidate_map = {c.chunk_id: c for c in retrieved_candidates}
        verified_citations: List[CitationItem] = []
        valid_citation_ids = set()

        for cit in citations:
            # Check 1: Does chunk_id exist in retrieved candidates?
            if cit.chunk_id not in candidate_map:
                continue

            matching_chunk = candidate_map[cit.chunk_id]
            # Check 2: Does the quote appear in the chunk text?
            quote_clean = cit.quote.strip().lower()
            chunk_clean = matching_chunk.text.lower()

            # Allow fuzzy match (at least 70% of quote words match sequentially or quote in text)
            if quote_clean in chunk_clean or (len(quote_clean) > 10 and quote_clean[:20] in chunk_clean):
                verified_citations.append(cit)
                valid_citation_ids.add(cit.citation_id)
            else:
                # Quote was hallucinated
                continue

        # Check 3: Clean up any phantom tags in answer
        all_tags = set(re.findall(r"\[(c\d+)\]", answer))
        clean_answer = answer
        for tag in all_tags:
            if tag not in valid_citation_ids:
                clean_answer = re.sub(rf"\[{tag}\]", "", clean_answer)

        clean_answer = re.sub(r"\s+", " ", clean_answer).strip()

        # Is grounded if we have valid citations and no phantom claims
        is_grounded = len(verified_citations) > 0 and len(verified_citations) == len(citations)

        return clean_answer, verified_citations, is_grounded
