"""
Celery configuration for asynchronous document ingestion queue.
"""
from celery import Celery
from backend.core.config import settings

celery_app = Celery(
    "rag_ingestion_worker",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=600  # 10 minutes max per document
)
