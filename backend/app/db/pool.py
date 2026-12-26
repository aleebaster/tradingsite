import logging
from typing import Optional

import asyncpg

from app.core.config import settings

logger = logging.getLogger(__name__)

_pool: Optional[asyncpg.Pool] = None


async def get_pool() -> Optional[asyncpg.Pool]:
    global _pool
    if _pool is None and settings.database_url:
        try:
            _pool = await asyncpg.create_pool(
                settings.database_url, min_size=1, max_size=5, command_timeout=30
            )
            logger.info("Database pool created")
        except Exception as e:
            logger.warning("Database unavailable: %s", e)
            _pool = None
    return _pool


async def close_pool() -> None:
    global _pool
    if _pool is not None:
        await _pool.close()
        _pool = None


async def db_status() -> dict:
    pool = await get_pool()
    if pool is None:
        return {"connected": False, "error": "No DATABASE_URL or connection failed"}
    try:
        async with pool.acquire() as conn:
            await conn.fetchval("SELECT 1")
        return {"connected": True}
    except Exception as e:
        return {"connected": False, "error": str(e)}
