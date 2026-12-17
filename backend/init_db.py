import os
import json
import urllib.parse
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
from app.db.base import Base
from app.db.session import engine, SessionLocal
from app.db.seed_data import init_database_data
import app.models

def ensure_database_exists():
    """Ensure the target PostgreSQL database exists if PostgreSQL is configured."""
    if not settings.DATABASE_URL.startswith("postgresql"):
        print("[Database Init] SQLite configured. Skipping PostgreSQL database creation.")
        return True

    clean_url = settings.DATABASE_URL.replace("postgresql+psycopg://", "postgresql://").replace("postgresql+psycopg2://", "postgresql://")
    parsed = urllib.parse.urlparse(clean_url)
    db_name = parsed.path.lstrip("/")
    user = parsed.username or "postgres"
    password = urllib.parse.unquote(parsed.password) if parsed.password else ""
    host = parsed.hostname or "localhost"
    port = parsed.port or 5432

    print(f"Connecting to PostgreSQL server at {host}:{port} as user '{user}'...")
    try:
        import psycopg
        conn = psycopg.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            dbname="postgres",
            autocommit=True
        )
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (db_name,))
            exists = cur.fetchone()
            if not exists:
                print(f"Database '{db_name}' does not exist. Creating...")
                cur.execute(f'CREATE DATABASE "{db_name}"')
                print(f"Database '{db_name}' created successfully.")
            else:
                print(f"Database '{db_name}' already exists.")
        conn.close()
        return True
    except Exception as e:
        print(f"PostgreSQL connection note: {type(e).__name__}. Will use active engine fallback if needed.")
        return False

def init_tables_and_seed():
    """Create all tables and seed the database with products, users, customers, and complaints."""
    print("Creating all tables via SQLAlchemy on active engine...")
    Base.metadata.create_all(bind=engine)
    print("Tables created successfully.")

    session = SessionLocal()
    try:
        init_database_data(session)
    except Exception as e:
        session.rollback()
        print(f"Error during seeding: {e}")
        raise
    finally:
        session.close()

if __name__ == "__main__":
    ensure_database_exists()
    init_tables_and_seed()
    print("\nDatabase initialization complete.")
