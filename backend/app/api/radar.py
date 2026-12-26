import asyncio
import time

from fastapi import APIRouter, Query

from app.bybit.rest import rest_client
from app.core.config import settings
from app.analytics.pressure import calculate_pressure

router = APIRouter(prefix="/radar", tags=["radar"])

DEFAULT_SYMBOLS = ["NEARUSDT", "BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT"]


async def _scan_one(symbol: str, category: str) -> dict:
    try:
        book = await rest_client.orderbook(symbol, 25, category)
        trades = await rest_client.recent_trades(symbol, 50, category)
        ticker = await rest_client.tickers(symbol, category)
        pressure = calculate_pressure(futures_book=book, trades=trades)
        score = pressure["score"]
        direction = "long" if score >= 65 else "short" if score <= 35 else None
        price = None
        try:
            price = float(ticker.get("lastPrice", 0))
        except (ValueError, TypeError):
            price = None
        signal = None
        if direction:
            signal = {
                "symbol": symbol,
                "category": category,
                "direction": direction,
                "price": price,
                "pressure": score,
                "pressure_label": pressure["label"],
                "risk_level": "high" if score >= 80 or score <= 20 else "medium",
                "status": "new",
                "reason": f"Pressure Index {score} ({pressure['label']})",
                "updated_at": int(time.time()),
            }
        return {"symbol": symbol, "pressure": pressure, "signal": signal, "error": None}
    except Exception as e:
        return {"symbol": symbol, "pressure": None, "signal": None, "error": str(e)}


@router.get("")
async def radar(symbols: str = Query(default=None), category: str = None):
    cat = category or settings.bybit_category
    sym_list = [s.strip().upper() for s in (symbols.split(",") if symbols else DEFAULT_SYMBOLS)] if symbols else DEFAULT_SYMBOLS
    results = await asyncio.gather(*[_scan_one(s, cat) for s in sym_list])
    signals = [r["signal"] for r in results if r.get("signal")]
    return {"category": cat, "results": results, "signals": signals, "scanned_at": int(time.time())}
