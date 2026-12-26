import time

from fastapi import APIRouter, Query

from app.bybit.rest import rest_client
from app.core.config import settings
from app.analytics.pressure import calculate_pressure

router = APIRouter(prefix="/pressure", tags=["pressure"])


@router.get("")
async def pressure(symbol: str = Query(default=None), category: str = None):
    sym = symbol or settings.bybit_symbol
    cat = category or settings.bybit_category
    book = await rest_client.orderbook(sym, 50, cat)
    trades = await rest_client.recent_trades(sym, 100, cat)
    ticker = await rest_client.tickers(sym, cat)
    oi_list = await rest_client.open_interest(sym, "5min", 5, cat)
    funding_list = await rest_client.funding_history(sym, 1, cat)

    funding_rate = None
    if funding_list:
        try:
            funding_rate = float(funding_list[0].get("fundingRate", 0))
        except (ValueError, TypeError):
            funding_rate = None

    oi_change_pct = None
    if len(oi_list) >= 2:
        try:
            o0 = float(oi_list[0].get("openInterest", 0))
            o1 = float(oi_list[1].get("openInterest", 0))
            if o1:
                oi_change_pct = (o0 - o1) / o1 * 100.0
        except (ValueError, TypeError):
            oi_change_pct = None

    price_change_pct = None
    try:
        price_change_pct = float(ticker.get("price24hPcnt", 0)) * 100.0
    except (ValueError, TypeError):
        price_change_pct = None

    spot_book = None
    try:
        spot_book = await rest_client.orderbook(sym, 50, "spot")
    except Exception:
        spot_book = None

    result = calculate_pressure(
        spot_book=spot_book,
        futures_book=book,
        trades=trades,
        funding_rate=funding_rate,
        oi_change_pct=oi_change_pct,
        price_change_pct=price_change_pct,
    )
    result["symbol"] = sym
    result["category"] = cat
    result["updated_at"] = int(time.time())
    result["funding_rate"] = funding_rate
    result["oi_change_pct"] = oi_change_pct
    result["price_change_pct"] = price_change_pct
    return result
