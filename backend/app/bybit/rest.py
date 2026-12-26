import asyncio
import time
from typing import Optional

import httpx

from app.core.config import settings


class BybitRestClient:
    def __init__(self) -> None:
        self._client = httpx.AsyncClient(base_url=settings.bybit_base_url, timeout=20.0)
        self._last_request = 0.0
        self._min_interval = 0.12  # ~8 req/s safe under Bybit limits

    async def _throttle(self) -> None:
        now = time.monotonic()
        delta = now - self._last_request
        if delta < self._min_interval:
            await asyncio.sleep(self._min_interval - delta)
        self._last_request = time.monotonic()

    async def get(self, path: str, params: Optional[dict] = None) -> dict:
        await self._throttle()
        try:
            r = await self._client.get(path, params=params)
            r.raise_for_status()
            data = r.json()
            if data.get("retCode", 0) != 0:
                raise RuntimeError(f"Bybit error {data.get('retCode')}: {data.get('retMsg')}")
            return data
        except Exception as e:
            raise RuntimeError(f"Bybit REST request failed: {e}")

    async def klines(self, symbol: str, interval: str, limit: int = 200, category: str = "linear") -> list:
        data = await self.get("/v5/market/kline", {
            "category": category, "symbol": symbol, "interval": interval, "limit": limit
        })
        return data.get("result", {}).get("list", [])

    async def orderbook(self, symbol: str, limit: int = 50, category: str = "linear") -> dict:
        data = await self.get("/v5/market/orderbook", {
            "category": category, "symbol": symbol, "limit": limit
        })
        return data.get("result", {})

    async def tickers(self, symbol: str, category: str = "linear") -> dict:
        data = await self.get("/v5/market/tickers", {
            "category": category, "symbol": symbol
        })
        lst = data.get("result", {}).get("list", [])
        return lst[0] if lst else {}

    async def open_interest(self, symbol: str, interval_time: str = "5min", limit: int = 200, category: str = "linear") -> list:
        data = await self.get("/v5/market/open-interest", {
            "category": category, "symbol": symbol, "intervalTime": interval_time, "limit": limit
        })
        return data.get("result", {}).get("list", [])

    async def funding_history(self, symbol: str, limit: int = 200, category: str = "linear") -> list:
        data = await self.get("/v5/market/funding/history", {
            "category": category, "symbol": symbol, "limit": limit
        })
        return data.get("result", {}).get("list", [])

    async def recent_trades(self, symbol: str, limit: int = 100, category: str = "linear") -> list:
        data = await self.get("/v5/market/recent-trade", {
            "category": category, "symbol": symbol, "limit": limit
        })
        return data.get("result", {}).get("list", [])

    async def instruments(self, category: str = "linear") -> list:
        data = await self.get("/v5/market/instruments-info", {
            "category": category, "limit": 1000
        })
        return data.get("result", {}).get("list", [])

    async def server_time(self) -> int:
        data = await self.get("/v5/market/time")
        return int(data.get("result", {}).get("timeSecond", 0))

    async def close(self) -> None:
        await self._client.aclose()


rest_client = BybitRestClient()
