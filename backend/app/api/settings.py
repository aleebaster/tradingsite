from fastapi import APIRouter

from app.core.config import settings
from app.db.pool import get_pool

router = APIRouter(prefix="/settings", tags=["settings"])


@router.get("")
async def get_settings():
    return {
        "bybit": {
            "testnet": settings.bybit_testnet,
            "category": settings.bybit_category,
            "symbol": settings.bybit_symbol,
        },
        "symbols_scan": ["NEARUSDT", "BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT"],
        "timeframes": ["1", "5", "15", "60", "240", "D"],
    }


@router.get("/pairs")
async def list_pairs():
    pool = await get_pool()
    if pool is None:
        return {"pairs": [], "db": "unavailable"}
    async with pool.acquire() as conn:
        rows = await conn.fetch("SELECT * FROM trading_pairs ORDER BY symbol")
    return {"pairs": [dict(r) for r in rows]}


@router.post("/pairs")
async def add_pair(payload: dict):
    pool = await get_pool()
    if pool is None:
        return {"saved": False, "reason": "database unavailable"}
    async with pool.acquire() as conn:
        await conn.execute(
            "INSERT INTO trading_pairs(symbol, category, enabled) VALUES ($1,$2,$3) ON CONFLICT (symbol, category) DO UPDATE SET enabled=EXCLUDED.enabled",
            payload.get("symbol"), payload.get("category", "linear"), bool(payload.get("enabled", True)),
        )
    return {"saved": True}
