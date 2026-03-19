# mypy: disable-error-code=import-untyped
# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false, reportUnknownVariableType=false, reportUnknownArgumentType=false, reportConstantRedefinition=false

from __future__ import annotations

import asyncio
import json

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
    """Install JSON codecs for JSON and JSONB columns."""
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
