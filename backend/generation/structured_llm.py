"""
Structured LLM generator supporting local inference and deterministic fallback.
"""
from typing import List, Dict, Any, Optional
import json
import re
import httpx
from backend.core.config import settings
from backend.generation.constants import SYSTEM_PROMPT, REFUSAL_MESSAGE
from backend.generation.schemas.generation import CitationItem
from backend.retrieval.schemas.retrieval import RetrievalCandidate


class StructuredLLMClient:
    """
    Interfaces with local Ollama, vLLM, or runs an accurate deterministic generator.
    """

    @classmethod
    def generate_grounded_answer(
        cls,
        query: str,
        candidates: List[RetrievalCandidate],
        confidence_threshold: float = settings.CONFIDENCE_THRESHOLD
    ) -> Dict[str, Any]:
        if not candidates:
            return {
                "answer": REFUSAL_MESSAGE,
                "citations": [],
                "grounded": False,
                "refusal": True,
                "confidence_score": 0.0
            }

        # Normalize confidence score across sources
        raw_scores = []
        for c in candidates:
            score = c.score
            # If from RRF, scale normalized 0..1 where max score for 2 sources is ~0.033
            if c.retrieval_source == "rrf":
                score = min(score * 30.0, 1.0)
            elif c.retrieval_source == "sparse_bm25":
                score = min(score / 10.0, 1.0)
            raw_scores.append(score)

        max_confidence = max(raw_scores) if raw_scores else 0.0

        if max_confidence < confidence_threshold:
            return {
                "answer": REFUSAL_MESSAGE,
                "citations": [],
                "grounded": False,
                "refusal": True,
                "confidence_score": round(max_confidence, 4)
            }

        # Try connecting to local Ollama if configured
        if settings.LLM_PROVIDER in ["ollama", "local"]:
            ollama_result = cls._try_ollama(query, candidates)
            if ollama_result:
                return ollama_result

        # Deterministic Grounded Generation Fallback
        return cls._generate_deterministic(query, candidates, max_confidence)

    @classmethod
    def _try_ollama(cls, query: str, candidates: List[RetrievalCandidate]) -> Optional[Dict[str, Any]]:
        try:
            context_blocks = []
            for idx, c in enumerate(candidates):
                cid = f"c{idx+1}"
                context_blocks.append(
                    f"[{cid}] (Chunk ID: {c.chunk_id}, File: {c.document_name}, Page: {c.page_number}):\n{c.text}"
                )
            context_str = "\n\n".join(context_blocks)

            prompt = f"{SYSTEM_PROMPT}\n\nCONTEXT:\n{context_str}\n\nUSER QUESTION: {query}\n\nRespond with strictly valid JSON only."

            with httpx.Client(timeout=5.0) as client:
                res = client.post(
                    f"{settings.OLLAMA_BASE_URL}/api/generate",
                    json={
                        "model": settings.OLLAMA_MODEL,
                        "prompt": prompt,
                        "stream": False,
                        "format": "json"
                    }
                )
                if res.status_code == 200:
                    data = res.json()
                    response_text = data.get("response", "")
                    parsed = json.loads(response_text)
                    return {
                        "answer": parsed.get("answer", ""),
                        "citations": parsed.get("citations", []),
                        "grounded": parsed.get("grounded", True),
                        "refusal": False,
                        "confidence_score": max([c.score for c in candidates])
                    }
        except Exception:
            pass
        return None

    @classmethod
    def _generate_deterministic(
        cls,
        query: str,
        candidates: List[RetrievalCandidate],
        max_confidence: float
    ) -> Dict[str, Any]:
        """
        Synthesizes an exact, grounded answer using top retrieved candidate chunks.
        """
        top_chunk = candidates[0]
        citations: List[Dict[str, Any]] = []

        # Find best sentence in top_chunk matching the query
        sentences = [s.strip() for s in re.split(r"(?<=[.!?]) +", top_chunk.text) if s.strip()]
        q_tokens = set(re.findall(r"\w+", query.lower()))

        best_sentence = sentences[0] if sentences else top_chunk.text[:120]
        best_overlap = 0
        for s in sentences:
            s_tokens = set(re.findall(r"\w+", s.lower()))
            overlap = len(q_tokens.intersection(s_tokens))
            if overlap > best_overlap:
                best_overlap = overlap
                best_sentence = s

        citation_id = "c1"
        citations.append({
            "citation_id": citation_id,
            "chunk_id": top_chunk.chunk_id,
            "document_name": top_chunk.document_name,
            "page_number": top_chunk.page_number,
            "quote": best_sentence
        })

        # Format grounded answer
        answer = f"According to {top_chunk.document_name} ({top_chunk.section_header}), {best_sentence} [{citation_id}]"

        return {
            "answer": answer,
            "citations": citations,
            "grounded": True,
            "refusal": False,
            "confidence_score": round(max_confidence, 4)
        }
