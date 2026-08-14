"""
Document API endpoints including file upload and chunk inspection.
"""
from typing import List, Optional
import os
import tempfile
from fastapi import APIRouter, Depends, UploadFile, File, Form, BackgroundTasks, status, HTTPException
from backend.documents.schemas.document import DocumentResponse, DocumentChunkResponse, DocumentUploadResponse, DocumentCreate
from backend.documents.service.document_service import DocumentService
from backend.documents.dependencies import get_document_service
from backend.documents.constants import ALLOWED_EXTENSIONS, MAX_FILE_SIZE_BYTES
from backend.auth.dependencies import get_current_user
from backend.auth.models.user import User
from backend.ingestion.tasks import execute_document_ingestion, process_document_task

router = APIRouter()


@router.post("/upload", response_model=DocumentUploadResponse, status_code=status.HTTP_202_ACCEPTED)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    allowed_roles: str = Form("admin,engineering,finance,hr"),
    current_user: User = Depends(get_current_user),
    doc_service: DocumentService = Depends(get_document_service)
):
    """
    Uploads a document (PDF, Markdown, CSV, TXT), parses, chunks, and indexes it asynchronously.
    """
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file format '{file_ext}'. Allowed: {list(ALLOWED_EXTENSIONS)}"
        )

    content = await file.read()
    if len(content) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File exceeds maximum allowed size of {MAX_FILE_SIZE_BYTES // (1024*1024)}MB."
        )

    roles_list = [r.strip() for r in allowed_roles.split(",") if r.strip()]
    if not roles_list:
        roles_list = ["admin", "engineering", "finance", "hr"]

    # Create document record
    doc_in = DocumentCreate(
        tenant_id=current_user.tenant_id,
        file_name=file.filename,
        file_type=file_ext.replace(".", ""),
        file_size=len(content),
        total_pages=1
    )
    doc = doc_service.repo.create_document(doc_in)

    # Ingestion execution (try Celery or run async background task)
    try:
        from backend.core.config import settings
        import redis
        r = redis.from_url(settings.REDIS_URL, socket_connect_timeout=1)
        r.ping()
        # Redis is available, dispatch Celery task
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as tmp:
            tmp.write(content)
            tmp_path = tmp.name

        process_document_task.delay(
            document_id=doc.id,
            file_path=tmp_path,
            file_name=file.filename,
            tenant_id=current_user.tenant_id,
            allowed_roles=roles_list
        )
    except Exception:
        # Fallback to FastAPI background task execution
        background_tasks.add_task(
            execute_document_ingestion,
            document_id=doc.id,
            file_bytes=content,
            file_name=file.filename,
            tenant_id=current_user.tenant_id,
            allowed_roles=roles_list
        )

    return DocumentUploadResponse(
        document_id=doc.id,
        file_name=file.filename,
        status="processing",
        message="Document uploaded and queued for layout-aware ingestion."
    )


@router.get("/", response_model=List[DocumentResponse])
def list_documents(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    doc_service: DocumentService = Depends(get_document_service)
):
    """
    Lists all documents belonging to the user's tenant.
    """
    return doc_service.list_documents(current_user.tenant_id, skip=skip, limit=limit)


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(
    document_id: str,
    current_user: User = Depends(get_current_user),
    doc_service: DocumentService = Depends(get_document_service)
):
    """
    Retrieves document metadata by ID within current tenant.
    """
    doc = doc_service.get_document(document_id, current_user.tenant_id)
    return DocumentResponse.model_validate(doc)


@router.get("/{document_id}/chunks", response_model=List[DocumentChunkResponse])
def get_document_chunks(
    document_id: str,
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    doc_service: DocumentService = Depends(get_document_service)
):
    """
    Inspects individual chunks and metadata for a document.
    """
    return doc_service.list_chunks(document_id, current_user.tenant_id, skip=skip, limit=limit)


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    document_id: str,
    current_user: User = Depends(get_current_user),
    doc_service: DocumentService = Depends(get_document_service)
):
    """
    Deletes a document and all associated chunks.
    """
    doc_service.delete_document(document_id, current_user.tenant_id)
    return None
