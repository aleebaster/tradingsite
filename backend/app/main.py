import json
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.bybit.stream import bybit_stream
from app.db.pool import get_pool, close_pool
from app.api.health import router as health_router
from app.api.market import router as market_router
from app.api.pressure import router as pressure_router
from app.api.smc import router as smc_router
from app.api.radar import router as radar_router
from app.api.etf import router as etf_router
from app.api.signals import router as signals_router
from app.api.settings import router as settings_router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await bybit_stream.start()
    pool = await get_pool()
    if pool is not None:
        try:
            with open("migrations/001_init.sql") as f:
                sql = f.read()
            async with pool.acquire() as conn:
                await conn.execute(sql)
            logger.info("DB migrations applied")
        except Exception as e:
            logger.warning("Migration failed: %s", e)
    # seed default pair
    try:
        await bybit_stream.subscribe([f"orderbook.50.{settings.bybit_symbol}", f"publicTrade.{settings.bybit_symbol}", f"tickers.{settings.bybit_symbol}"])
    except Exception:
        pass
    yield
    await bybit_stream.stop()
    await close_pool()


app = FastAPI(title="Liquidar Lab API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, prefix="/api")
app.include_router(market_router, prefix="/api")
app.include_router(pressure_router, prefix="/api")
app.include_router(smc_router, prefix="/api")
app.include_router(radar_router, prefix="/api")
app.include_router(etf_router, prefix="/api")
app.include_router(signals_router, prefix="/api")
app.include_router(settings_router, prefix="/api")


# Frontend WS clients
_clients: set[WebSocket] = set()


async def _broadcast(msg: dict) -> None:
    dead = []
    for c in list(_clients):
        try:
            await c.send_text(json.dumps(msg))
        except Exception:
            dead.append(c)
    for c in dead:
        _clients.discard(c)


async def _bybit_handler(msg: dict) -> None:
    await _broadcast({"type": "bybit", "data": msg})


bybit_stream.add_handler(_bybit_handler)


@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    _clients.add(ws)
    try:
        while True:
            data = await ws.receive_text()
            try:
                req = json.loads(data)
            except json.JSONDecodeError:
                continue
            if req.get("op") == "subscribe":
                topics = req.get("args", [])
                await bybit_stream.subscribe(topics)
                await ws.send_text(json.dumps({"type": "subscribed", "args": topics}))
            elif req.get("op") == "ping":
                await ws.send_text(json.dumps({"op": "pong"}))
    except WebSocketDisconnect:
        pass
    finally:
        _clients.discard(ws)
