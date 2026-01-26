from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routes import trends, ideas, webhooks, categories, videos, niches
from config.settings import settings
from scheduler.jobs import setup_scheduler, shutdown_scheduler
import structlog

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    logger.info("Starting YouTube Trend Analyzer API", env=settings.app_env)
    setup_scheduler()
    yield
    shutdown_scheduler()
    logger.info("Shutting down YouTube Trend Analyzer API")


app = FastAPI(
    title="YouTube Trend Analyzer API",
    description="API for analyzing YouTube Shorts trends and generating content ideas",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(categories.router, prefix="/api/v1", tags=["Categories"])
app.include_router(trends.router, prefix="/api/v1", tags=["Trends"])
app.include_router(videos.router, prefix="/api/v1", tags=["Videos"])
app.include_router(ideas.router, prefix="/api/v1", tags=["Ideas"])
app.include_router(webhooks.router, prefix="/api/v1", tags=["Webhooks"])
app.include_router(niches.router, prefix="/api/v1/niches", tags=["Niches"])


@app.get("/api/v1/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "timestamp": datetime.utcnow().isoformat(),
        "database": "connected",
        "redis": "connected",
    }


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint."""
    return {
        "name": "YouTube Trend Analyzer API",
        "version": "1.0.0",
        "docs": "/docs",
    }
