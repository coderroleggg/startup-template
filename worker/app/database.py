from __future__ import annotations

from beartype import beartype
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.config import settings

engine: AsyncEngine = create_async_engine(
    settings.database_url,
    pool_size=20,
    max_overflow=10,
    echo=False,
)

async_session_factory: async_sessionmaker[AsyncSession] = async_sessionmaker(
    engine,
    expire_on_commit=False,
)


@beartype
async def get_session() -> AsyncSession:
    """Create and return a new async database session."""
    return async_session_factory()


@beartype
async def dispose_engine() -> None:
    """Dispose of the database engine and close all connections."""
    await engine.dispose()
