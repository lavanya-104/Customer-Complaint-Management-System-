import os
import tempfile
import urllib.parse
from typing import Generator
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from app.core.config import settings
from app.db.base import Base

def _get_sqlite_fallback_engine():
    is_serverless = bool(os.getenv("VERCEL") or os.getenv("AWS_LAMBDA_FUNCTION_NAME"))
    backend_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    if is_serverless or not os.access(backend_dir, os.W_OK):
        fallback_db_path = os.path.join(tempfile.gettempdir(), "goodspace_dev.db")
    else:
        fallback_db_path = os.path.join(backend_dir, "goodspace_dev.db")
    sqlite_url = f"sqlite:///{fallback_db_path}"
    print(f"[Database] Activating SQLite database: {sqlite_url}")
    return create_engine(
        sqlite_url,
        connect_args={"check_same_thread": False},
        echo=False
    )

def create_canonical_engine():
    target_url = settings.DATABASE_URL
    if target_url.startswith("postgres://"):
        target_url = target_url.replace("postgres://", "postgresql+psycopg://", 1)
    elif target_url.startswith("postgresql://") and "+psycopg" not in target_url:
        target_url = target_url.replace("postgresql://", "postgresql+psycopg://", 1)

    is_serverless = bool(os.getenv("VERCEL") or os.getenv("AWS_LAMBDA_FUNCTION_NAME"))

    # Check if target is PostgreSQL
    if target_url.startswith("postgresql"):
        # Avoid cold-start timeout if running on Vercel with default localhost DATABASE_URL
        if is_serverless and ("@localhost:" in target_url or "@127.0.0.1:" in target_url):
            print("[Database] Serverless environment detected without external DATABASE_URL.")
            return _get_sqlite_fallback_engine()
        try:
            # Test engine with a short timeout
            test_engine = create_engine(
                target_url,
                pool_pre_ping=True,
                connect_args={"connect_timeout": 3} if "psycopg" in target_url else {}
            )
            with test_engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            
            # Connection succeeded
            parsed = urllib.parse.urlparse(target_url.replace("postgresql+psycopg://", "postgresql://"))
            db_name = parsed.path.lstrip("/") or "goodspace_db"
            print(f"[Database] Active database: PostgreSQL ({db_name}) at {parsed.hostname or 'localhost'}")
            return test_engine
        except Exception as e:
            # Fallback to SQLite in development/demo environment
            print(f"[Database] PostgreSQL connection failed (credentials or server unreachable).")
            return _get_sqlite_fallback_engine()

    # If already SQLite
    if target_url.startswith("sqlite"):
        print(f"[Database] Active database: SQLite ({target_url})")
        return create_engine(
            target_url,
            connect_args={"check_same_thread": False},
            echo=False
        )

    # Generic fallback
    print(f"[Database] Using configured DATABASE_URL")
    return create_engine(target_url, pool_pre_ping=True)

engine = create_canonical_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
