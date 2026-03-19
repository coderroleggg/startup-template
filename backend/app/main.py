from __future__ import annotations

from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from beartype import beartype
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import close_pool
from app.migrations import run_sql_migrations
from app.routers import auth, jobs, llms, payments, transactions


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    """Apply SQL migrations on startup and close the pool on shutdown."""
    _ = application
    await run_sql_migrations(settings.database_url)
    try:
        yield
    finally:
        await close_pool()


@beartype
def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    application = FastAPI(
        title="Backend API",
        description="Backend service with auth, credits, payments, and async jobs.",
        version="0.1.0",
        lifespan=lifespan,
    )

    # CORS middleware
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.get_cors_origins(),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include routers
    application.include_router(auth.router)
    application.include_router(transactions.router)
    application.include_router(payments.router)
    application.include_router(jobs.router)
    application.include_router(llms.router)

    return application


app = create_app()


@app.get("/")
@beartype
async def root() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "ok", "message": "Backend API is running"}
