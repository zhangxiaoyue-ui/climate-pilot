"""ClimatePilot — FastAPI Application Entry Point."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import ENVIRONMENT
from app.database import ensure_data_dir, init_db
from app.middleware.observability import ObservabilityMiddleware
from app.middleware.error_handler import generic_exception_handler, timeout_exception_handler
from app.routers import advice_router, user_router, feedback_router, history_router, auth_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    ensure_data_dir()
    init_db()
    yield


app = FastAPI(
    title="ClimatePilot API",
    description="AI 天气行动助手 — 穿搭 & 出行建议",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:3001", "http://127.0.0.1:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Observability
app.add_middleware(ObservabilityMiddleware)

# Exception handlers
app.add_exception_handler(Exception, generic_exception_handler)
app.add_exception_handler(TimeoutError, timeout_exception_handler)

# Routers — all mounted under /api/v1
app.include_router(advice_router, prefix="/api/v1", tags=["Advice"])
app.include_router(user_router, prefix="/api/v1", tags=["User"])
app.include_router(feedback_router, prefix="/api/v1", tags=["Feedback"])
app.include_router(history_router, prefix="/api/v1", tags=["History"])
app.include_router(auth_router, prefix="/api/v1", tags=["Auth"])


@app.get("/api/v1/health")
async def health():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "db": "connected",
        "weather_api": "configured",
        "openai_api": "configured",
        "version": "0.1.0",
        "environment": ENVIRONMENT,
    }
