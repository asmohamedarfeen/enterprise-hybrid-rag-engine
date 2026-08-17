"""
Sparse lexical keyword search using Okapi BM25 scoring.
Handles exact error codes (e.g. E-4021) and specific clause lookups where embeddings fail.
"""
from typing import List, Dict, Tuple
import math
import re
from backend.documents.models.document_chunk import DocumentChunk
from backend.retrieval.schemas.retrieval import RetrievalCandidate


class BM25Retriever:
    """
    Okapi BM25 implementation for lexical candidate retrieval.
    """
    def __init__(self, k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b

    @staticmethod
    def tokenize(text: str) -> List[str]:
        # Preserve error codes with hyphens, underscores, dots, e.g. "E-4021", "4.2b"
        tokens = re.findall(r"[A-Za-z0-9_\-\.]+", text.lower())
        return tokens

    def search(
        self,
        query: str,
        candidate_chunks: List[DocumentChunk],
        top_k: int = 25
    ) -> List[RetrievalCandidate]:
        if not candidate_chunks:
            return []

        query_tokens = self.tokenize(query)
        if not query_tokens:
            return []

        # Corpus statistics
        doc_count = len(candidate_chunks)
        doc_tokens_list: List[List[str]] = []
        doc_lens: List[int] = []
        doc_freq: Dict[str, int] = {}

        for chunk in candidate_chunks:
            tokens = self.tokenize(chunk.text)
            doc_tokens_list.append(tokens)
            doc_lens.append(len(tokens))
            unique_terms = set(tokens)
            for term in unique_terms:
                doc_freq[term] = doc_freq.get(term, 0) + 1

        avg_doc_len = sum(doc_lens) / max(doc_count, 1)

        # IDF computation
        idf: Dict[str, float] = {}
        for term in set(query_tokens):
            df = doc_freq.get(term, 0)
            # Standard BM25 IDF
            idf[term] = math.log(1.0 + (doc_count - df + 0.5) / (df + 0.5))

        # Score documents
        scored_candidates: List[Tuple[float, DocumentChunk]] = []
        for idx, chunk in enumerate(candidate_chunks):
            tokens = doc_tokens_list[idx]
            d_len = doc_lens[idx]
            if d_len == 0:
                continue

            term_counts: Dict[str, int] = {}
            for t in tokens:
                term_counts[t] = term_counts.get(t, 0) + 1

            score = 0.0
            for q_term in query_tokens:
                if q_term not in term_counts:
                    continue
                tf = term_counts[q_term]
                term_idf = idf.get(q_term, 0.0)
                numerator = tf * (self.k1 + 1.0)
                denominator = tf + self.k1 * (1.0 - self.b + self.b * (d_len / avg_doc_len))
                score += term_idf * (numerator / denominator)

            if score > 0.0:
                scored_candidates.append((score, chunk))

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
                retrieval_source="sparse_bm25",
                rank=rank + 1
            ))

        return results
