"""
FastAPI application entrypoint registering all modular routers and middleware.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import backend.core.init_models  # Ensure all SQLAlchemy models are registered
from backend.core.config import settings
from backend.core.database import Base, engine
from backend.auth.routes import router as auth_router
from backend.tenants.routes import router as tenant_router
from backend.documents.routes import router as document_router
from backend.retrieval.routes import router as retrieval_router
from backend.generation.routes import router as generation_router
from backend.evals.routes import router as evals_router

# Initialize database schema if not present
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    description="Enterprise Multi-Tenant Hybrid RAG & Knowledge Retrieval Infrastructure Engine",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url=f"{settings.API_V1_STR}/docs",
    redoc_url=f"{settings.API_V1_STR}/redoc"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount feature routers following AGENT.md modular architecture
app.include_router(auth_router, prefix=f"{settings.API_V1_STR}/auth", tags=["Authentication & RBAC"])
app.include_router(tenant_router, prefix=f"{settings.API_V1_STR}/tenants", tags=["Tenants & Workspaces"])
app.include_router(document_router, prefix=f"{settings.API_V1_STR}/documents", tags=["Documents & Ingestion"])
app.include_router(retrieval_router, prefix=f"{settings.API_V1_STR}/retrieval", tags=["Hybrid Retrieval"])
app.include_router(generation_router, prefix=f"{settings.API_V1_STR}/generation", tags=["Grounded Generation"])
app.include_router(evals_router, prefix=f"{settings.API_V1_STR}/evals", tags=["Automated Evaluations"])


@app.get("/health", tags=["Health"])
def health_check():
    """
    Service health check endpoint.
    """
    return {
        "status": "healthy",
        "service": settings.PROJECT_NAME,
        "database": "connected"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
