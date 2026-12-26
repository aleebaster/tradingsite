
from fastapi import APIRouter, Query

from app.bybit.rest import rest_client
from app.core.config import settings

router = APIRouter(prefix="/market", tags=["market"])


@router.get("/klines")
async def klines(symbol: str = Query(default=None), interval: str = "15", limit: int = 200, category: str = None):
    sym = symbol or settings.bybit_symbol
    cat = category or settings.bybit_category
    data = await rest_client.klines(sym, interval, limit, cat)
    out = []
    for row in data:
        # Bybit returns [startTime, open, high, low, close, volume, turnover]
        out.append({
            "time": int(int(row[0]) / 1000),
            "open": float(row[1]),
            "high": float(row[2]),
            "low": float(row[3]),
            "close": float(row[4]),
            "volume": float(row[5]),
        })
    out.reverse()
    return {"symbol": sym, "category": cat, "interval": interval, "candles": out}


@router.get("/orderbook")
async def orderbook(symbol: str = Query(default=None), limit: int = 50, category: str = None):
    sym = symbol or settings.bybit_symbol
    cat = category or settings.bybit_category
    data = await rest_client.orderbook(sym, limit, cat)
    return {"symbol": sym, "category": cat, "bids": data.get("b", []), "asks": data.get("a", []), "ts": data.get("ts")}


@router.get("/ticker")
async def ticker(symbol: str = Query(default=None), category: str = None):
    sym = symbol or settings.bybit_symbol
    cat = category or settings.bybit_category
    data = await rest_client.tickers(sym, cat)
    return {"symbol": sym, "category": cat, "ticker": data}


@router.get("/trades")
async def trades(symbol: str = Query(default=None), limit: int = 100, category: str = None):
    sym = symbol or settings.bybit_symbol
    cat = category or settings.bybit_category
    data = await rest_client.recent_trades(sym, limit, cat)
    return {"symbol": sym, "category": cat, "trades": data}


@router.get("/open-interest")
async def open_interest(symbol: str = Query(default=None), interval: str = "5min", limit: int = 200, category: str = None):
    sym = symbol or settings.bybit_symbol
    cat = category or settings.bybit_category
    data = await rest_client.open_interest(sym, interval, limit, cat)
    return {"symbol": sym, "category": cat, "list": data}


@router.get("/funding")
async def funding(symbol: str = Query(default=None), limit: int = 200, category: str = None):
    sym = symbol or settings.bybit_symbol
    cat = category or settings.bybit_category
    data = await rest_client.funding_history(sym, limit, cat)
    return {"symbol": sym, "category": cat, "list": data}


@router.get("/instruments")
async def instruments(category: str = None):
    cat = category or settings.bybit_category
    data = await rest_client.instruments(cat)
    return {"category": cat, "list": data}
