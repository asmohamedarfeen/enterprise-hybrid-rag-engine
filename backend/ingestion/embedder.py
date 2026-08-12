"""
Dense embedding generator using local HuggingFace SentenceTransformers.
Includes offline/deterministic fallback for lightweight tests and environments.
"""
from typing import List
import hashlib
import numpy as np
from backend.core.config import settings

_model_instance = None


def get_embedding_model():
    """
    Lazy singleton loader for the SentenceTransformer embedding model.
    """
    global _model_instance
    if _model_instance is None:
        try:
            from sentence_transformers import SentenceTransformer
            # Load local model
            _model_instance = SentenceTransformer(settings.EMBEDDING_MODEL_NAME)
        except Exception as e:
            print(f"Notice: Loading fallback deterministic embedding generator: {e}")
            _model_instance = "fallback"
    return _model_instance


class EmbeddingGenerator:
    """
    Generates normalized 384-dimensional dense vectors for text passages and queries.
    """

    @classmethod
    def generate_embeddings(cls, texts: List[str]) -> List[List[float]]:
        if not texts:
            return []

        model = get_embedding_model()
        if model != "fallback":
            try:
                embeddings = model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
                return [arr.tolist() for arr in embeddings]
            except Exception as ex:
                print(f"Warning: SentenceTransformer encode error ({ex}), using deterministic embedding.")

        # Deterministic mathematical pseudo-embedding generator (dim 384)
        dim = settings.EMBEDDING_DIM
        results = []
        for text in texts:
            vec = np.zeros(dim, dtype=np.float32)
            for token in text.lower().split():
                token_hash = int(hashlib.md5(token.encode("utf-8")).hexdigest(), 16)
                idx = token_hash % dim
                vec[idx] += 1.0
            norm = np.linalg.norm(vec)
            if norm > 0:
                vec = vec / norm
            results.append(vec.tolist())
        return results

    @classmethod
    def generate_single(cls, text: str) -> List[float]:
        return cls.generate_embeddings([text])[0]
