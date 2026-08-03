"""
Configuration management using Pydantic Settings.
"""
from typing import List
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables or defaults.
    """
    PROJECT_NAME: str = "Enterprise Hybrid RAG Engine"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = "super-secret-development-key-change-in-production-rag-2026"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 1 day

    # Database & Cache
    DATABASE_URL: str = "sqlite:///./enterprise_rag.db"
    POSTGRES_DB_URL: str = "postgresql://rag_user:rag_password@localhost:5432/enterprise_rag"
    REDIS_URL: str = "redis://localhost:6379/0"

    # AI & Embedding models
    EMBEDDING_MODEL_NAME: str = "all-MiniLM-L6-v2"
    EMBEDDING_DIM: int = 384
    RERANKER_MODEL_NAME: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    
    # LLM Settings
    LLM_PROVIDER: str = "local"  # "local", "ollama", "mock", "openai"
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3.2:latest"
    
    # Retrieval Hyperparameters
    DENSE_TOP_K: int = 25
    SPARSE_TOP_K: int = 25
    RRF_K: int = 60
    FUSED_TOP_K: int = 15
    RERANK_TOP_K: int = 5
    CONFIDENCE_THRESHOLD: float = 0.25

    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://localhost:3000", "*"]

    class Config:
        case_sensitive = True
        env_file = ".env"
        extra = "allow"


settings = Settings()
