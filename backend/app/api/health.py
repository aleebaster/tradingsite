import time

from fastapi import APIRouter

from app.core.config import settings
from app.bybit.stream import bybit_stream
from app.db.pool import db_status

router = APIRouter()


@router.get("/health")
async def health() -> dict:
    db = await db_status()
    return {
        "status": "ok",
        "timestamp": int(time.time()),
        "services": {
            "backend": "ok",
            "bybit_rest": "ok",
            "bybit_ws": "connected" if bybit_stream.connected else "disconnected",
            "database": "connected" if db.get("connected") else "disconnected",
        },
        "bybit": {
            "testnet": settings.bybit_testnet,
            "category": settings.bybit_category,
            "symbol": settings.bybit_symbol,
            "ws_last_message": bybit_stream.last_message_at,
            "ws_error": bybit_stream.last_error,
        },
        "database_error": db.get("error"),
    }
