# mypy: disable-error-code=import-untyped
# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false, reportUnknownVariableType=false, reportUnknownArgumentType=false, reportConstantRedefinition=false

from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncGenerator
from typing import cast

import asyncpg
from beartype import beartype

from app.config import settings

_pool: asyncpg.Pool | None = None
_pool_lock = asyncio.Lock()


@beartype
def normalize_database_url(database_url: str) -> str:
    """Convert SQLAlchemy-style DSNs into asyncpg-compatible DSNs."""
    if database_url.startswith("postgresql+asyncpg://"):
        return database_url.replace("postgresql+asyncpg://", "postgresql://", 1)
    return database_url


async def _init_connection(connection: asyncpg.Connection) -> None:
    """Install JSON codecs so JSONB columns map to Python objects."""
    await connection.set_type_codec(
        "json",
        encoder=json.dumps,
        decoder=json.loads,
        schema="pg_catalog",
    )
    await connection.set_type_codec(
        "jsonb",
        encoder=json.dumps,
        decoder=json.loads,
        schema="pg_catalog",
        format="text",
    )


class DbSession:
    """Thin wrapper around a transactional asyncpg connection."""

    def __init__(self, connection: object) -> None:
        self._connection = cast(asyncpg.Connection, connection)

    @beartype
    async def execute(self, query: str, *args: object) -> str:
        """Execute a statement and return asyncpg status text."""
        return await self._connection.execute(query, *args)

    @beartype
    async def fetch(self, query: str, *args: object) -> list[asyncpg.Record]:
        """Fetch multiple rows."""
        rows = await self._connection.fetch(query, *args)
        return list(rows)

    @beartype
    async def fetchrow(
        self,
        query: str,
        *args: object,
    ) -> asyncpg.Record | None:
        """Fetch a single row."""
        return await self._connection.fetchrow(query, *args)

    @beartype
    async def fetchval(self, query: str, *args: object) -> object | None:
        """Fetch a single scalar value."""
        return cast(object | None, await self._connection.fetchval(query, *args))


@beartype
async def get_pool() -> asyncpg.Pool:
    """Create the global asyncpg pool lazily."""
    global _pool
    if _pool is not None:
        return _pool

    async with _pool_lock:
        if _pool is None:
            _pool = await asyncpg.create_pool(
                dsn=normalize_database_url(settings.database_url),
                min_size=1,
                max_size=20,
                init=_init_connection,
            )
    return _pool


@beartype
async def close_pool() -> None:
    """Close the global asyncpg pool."""
    global _pool
    if _pool is not None:
        await _pool.close()
        _pool = None


@beartype
async def get_db() -> AsyncGenerator[DbSession, None]:
    """Yield a transactional database session for a request."""
    pool = await get_pool()
    async with pool.acquire() as connection:
        transaction = connection.transaction()
        await transaction.start()
        session = DbSession(connection)
        try:
            yield session
            await transaction.commit()
        except Exception:
            await transaction.rollback()
            raise
