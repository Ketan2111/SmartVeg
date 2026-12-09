"""FastAPI application entry point."""
import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api.router import api_router
from app.core.config import settings
from app.database import base  # noqa: F401  (ensures all models are imported)
from app.database.session import SessionLocal, client, database, ensure_indexes

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("smartveg")


@asynccontextmanager
async def lifespan(app: FastAPI):
    client.admin.command("ping")
    ensure_indexes()
    if settings.ENVIRONMENT == "development":
        from app.seed import create_markets

        db = SessionLocal()
        try:
            create_markets(db)
        finally:
            db.close()
        logger.info("MongoDB database ready (%s)", settings.MONGODB_DATABASE)
    if settings.STORAGE_BACKEND == "local":
        os.makedirs(settings.LOCAL_STORAGE_DIR, exist_ok=True)
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="AI-driven smart vegetable waste collection and resource recovery system.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_origin_regex=settings.CORS_ORIGIN_REGEX or None,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve locally stored uploads only for development/local-storage deployments.
if settings.STORAGE_BACKEND == "local":
    os.makedirs(settings.LOCAL_STORAGE_DIR, exist_ok=True)
    app.mount("/storage", StaticFiles(directory=settings.LOCAL_STORAGE_DIR), name="storage")

app.include_router(api_router, prefix=settings.API_V1_PREFIX)


@app.get("/", tags=["Health"])
def root():
    return {
        "service": settings.APP_NAME,
        "status": "ok",
        "docs": "/docs",
        "api_prefix": settings.API_V1_PREFIX,
    }


@app.get("/health", tags=["Health"])
def health():
    try:
        database.command("ping")
    except Exception:
        return JSONResponse(
            status_code=503,
            content={"status": "unhealthy", "database": "mongodb"},
        )
    return {"status": "healthy", "database": "mongodb"}
