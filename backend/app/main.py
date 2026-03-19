from __future__ import annotations

from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from beartype import beartype
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import auth, jobs, llms, payments, transactions


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    """Create database tables on startup."""
    from app.database import engine, Base
    from app.models import User, Credit, Job, UserToken  # noqa: F401

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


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
        CORSMiddleware,  # type: ignore[arg-type]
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
