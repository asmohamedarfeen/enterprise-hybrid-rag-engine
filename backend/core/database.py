"""
Database engine and session management with pgvector & SQLite compatibility.
"""
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from backend.core.config import settings

# Determine DB URL: prefer postgres if environment dictates, fallback to sqlite for frictionless local run
DB_URL = os.getenv("DATABASE_URL", settings.DATABASE_URL)

# SQLite connect_args
connect_args = {"check_same_thread": False} if DB_URL.startswith("sqlite") else {}

engine = create_engine(
    DB_URL,
    echo=False,
    connect_args=connect_args
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """
    FastAPI dependency that provides a database session and safely closes it.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
