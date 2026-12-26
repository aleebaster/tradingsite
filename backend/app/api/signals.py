import time
from typing import Optional

from fastapi import APIRouter

from app.db.pool import get_pool

router = APIRouter(prefix="/signals", tags=["signals"])


@router.get("")
async def list_signals(symbol: Optional[str] = None, limit: int = 100):
    pool = await get_pool()
    if pool is None:
        return {"signals": [], "db": "unavailable"}
    async with pool.acquire() as conn:
        if symbol:
            rows = await conn.fetch(
                "SELECT * FROM signals WHERE symbol=$1 ORDER BY created_at DESC LIMIT $2", symbol, limit
            )
        else:
            rows = await conn.fetch("SELECT * FROM signals ORDER BY created_at DESC LIMIT $1", limit)
    return {"signals": [dict(r) for r in rows]}


@router.post("")
async def create_signal(payload: dict):
    pool = await get_pool()
    if pool is None:
        return {"saved": False, "reason": "database unavailable"}
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """INSERT INTO signals (symbol, category, timeframe, direction, price, status, reason, confidence, risk_level, stop_loss, take_profit, risk_reward)
               VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11,$12) RETURNING id""",
            payload.get("symbol"), payload.get("category", "linear"), payload.get("timeframe", "15m"),
            payload.get("direction"), float(payload.get("price", 0)), payload.get("status", "new"),
            payload.get("reason"), payload.get("confidence"), payload.get("risk_level"),
            payload.get("stop_loss"), payload.get("take_profit"), payload.get("risk_reward"),
        )
    return {"saved": True, "id": row["id"] if row else None, "created_at": int(time.time())}


@router.get("/events")
async def list_events(symbol: Optional[str] = None, limit: int = 100):
    pool = await get_pool()
    if pool is None:
        return {"events": [], "db": "unavailable"}
    async with pool.acquire() as conn:
        if symbol:
            rows = await conn.fetch(
                "SELECT * FROM events WHERE symbol=$1 ORDER BY created_at DESC LIMIT $2", symbol, limit
            )
        else:
            rows = await conn.fetch("SELECT * FROM events ORDER BY created_at DESC LIMIT $1", limit)
    return {"events": [dict(r) for r in rows]}
