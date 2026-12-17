from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.db.base import Base
from app.db.session import engine, SessionLocal
import app.models # Ensure all models are registered
from app.api.v1.router import api_router
from app.db.seed_data import init_database_data

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure database schema is created and seeded if empty
    try:
        Base.metadata.create_all(bind=engine)
        with SessionLocal() as db:
            from app.models.user import User
            if db.query(User).first() is None:
                init_database_data(db)
    except Exception as e:
        print(f"[Startup Warning] Could not auto-create/seed database tables: {e}")
        
    # Seed authentic catalogue and initial records if empty
    # Preload local ML models into memory
    try:
        from app.services.ai_nlp_service import ai_nlp_service
        loaded = ai_nlp_service.load_models()
        if loaded:
            print("[Lifespan] ResolveAI ML model artifacts loaded successfully.")
        else:
            print("[Lifespan Warning] Could not preload ResolveAI ML models.")
    except Exception as e:
        print(f"[Lifespan Warning] Error loading ML models: {e}")

    # Preload GoodSpace Hybrid Complaint Resolution Engine index from PostgreSQL
    try:
        from app.services.complaint_resolution_engine import get_resolution_engine
        with SessionLocal() as db:
            engine_inst = get_resolution_engine(db)
            print(f"[Lifespan] GoodSpace Hybrid Complaint Resolution Engine initialized ({len(engine_inst.cases)} resolved cases indexed).")
    except Exception as e:
        print(f"[Lifespan Warning] Error preloading Complaint Resolution Engine: {e}")

    yield

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Unified Backend API for Goodspace Customer Storefront & ResolveAI Intelligence Dashboard",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan
)

# CORS middleware configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_origin_regex=r"^(http:\/\/(localhost|127\.0\.0\.1)(:[0-9]+)?|https:\/\/([a-zA-Z0-9-]+\.)?vercel\.app)$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount canonical v1 API routes at both /api/v1 and /api for full frontend compatibility
app.include_router(api_router, prefix="/api/v1")
app.include_router(api_router, prefix="/api")

@app.get("/", tags=["Root"])
def root():
    return {
        "message": f"Welcome to {settings.PROJECT_NAME}",
        "docs": "/docs",
        "health": "/health",
        "api_v1": "/api/v1"
    }

@app.get("/health", tags=["Root"])
def health_probe():
    return {
        "status": "healthy",
        "app": settings.PROJECT_NAME,
        "database": "PostgreSQL 18 (goodspace_db)" if "postgresql" in settings.DATABASE_URL else "SQLite"
    }
