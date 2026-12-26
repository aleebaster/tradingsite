from fastapi import APIRouter, Query

from app.bybit.rest import rest_client
from app.core.config import settings
from app.analytics.smc import analyze_smc

router = APIRouter(prefix="/smc", tags=["smc"])


@router.get("")
async def smc(symbol: str = Query(default=None), interval: str = "15", category: str = None):
    sym = symbol or settings.bybit_symbol
    cat = category or settings.bybit_category
    data = await rest_client.klines(sym, interval, 200, cat)
    candles = []
    for row in data:
        candles.append({
            "time": int(int(row[0]) / 1000),
            "open": float(row[1]),
            "high": float(row[2]),
            "low": float(row[3]),
            "close": float(row[4]),
            "volume": float(row[5]),
        })
    candles.reverse()
    result = analyze_smc(candles)
    result["symbol"] = sym
    result["category"] = cat
    result["interval"] = interval
    return result
