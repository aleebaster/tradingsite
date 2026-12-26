import asyncio
import json
import logging
import time
from typing import Callable, Awaitable, Optional

import websockets

from app.core.config import settings

logger = logging.getLogger(__name__)

MessageHandler = Callable[[dict], Awaitable[None]]


class BybitPublicStream:
    """Connects to Bybit V5 public WebSocket, maintains subscriptions, auto-reconnects."""

    def __init__(self) -> None:
        self._ws: Optional[websockets.WebSocketClientProtocol] = None
        self._running = False
        self._subscriptions: set[str] = set()
        self._handlers: list[MessageHandler] = []
        self._task: Optional[asyncio.Task] = None
        self._ping_task: Optional[asyncio.Task] = None
        self.connected = False
        self.last_message_at = 0.0
        self.last_error: Optional[str] = None
        self._lock = asyncio.Lock()

    def add_handler(self, handler: MessageHandler) -> None:
        self._handlers.append(handler)

    async def subscribe(self, topics: list[str]) -> None:
        async with self._lock:
            new = [t for t in topics if t not in self._subscriptions]
            for t in new:
                self._subscriptions.add(t)
            if new and self._ws and self.connected:
                await self._send_subscribe(new)

    async def unsubscribe(self, topics: list[str]) -> None:
        async with self._lock:
            for t in topics:
                self._subscriptions.discard(t)
            if topics and self._ws and self.connected:
                try:
                    await self._ws.send(json.dumps({"op": "unsubscribe", "args": topics}))
                except Exception:
                    pass

    async def _send_subscribe(self, topics: list[str]) -> None:
        if not self._ws:
            return
        for i in range(0, len(topics), 10):  # Bybit allows up to 10 args per request
            chunk = topics[i:i + 10]
            await self._ws.send(json.dumps({"op": "subscribe", "args": chunk}))

    async def start(self) -> None:
        if self._running:
            return
        self._running = True
        self._task = asyncio.create_task(self._loop())
        self._ping_task = asyncio.create_task(self._ping_loop())

    async def stop(self) -> None:
        self._running = False
        if self._ping_task:
            self._ping_task.cancel()
        if self._task:
            self._task.cancel()
        if self._ws:
            await self._ws.close()

    async def _ping_loop(self) -> None:
        while self._running:
            await asyncio.sleep(20)
            if self._ws and self.connected:
                try:
                    await self._ws.send(json.dumps({"op": "ping"}))
                except Exception:
                    pass

    async def _loop(self) -> None:
        backoff = 1.0
        while self._running:
            try:
                url = f"{settings.bybit_ws_url}/{settings.bybit_category}"
                async with websockets.connect(url, ping_interval=None, open_timeout=15) as ws:
                    self._ws = ws
                    self.connected = True
                    self.last_error = None
                    backoff = 1.0
                    logger.info("Bybit WS connected: %s", url)
                    if self._subscriptions:
                        await self._send_subscribe(list(self._subscriptions))
                    async for raw in ws:
                        self.last_message_at = time.time()
                        try:
                            msg = json.loads(raw)
                        except json.JSONDecodeError:
                            continue
                        if msg.get("op") == "pong":
                            continue
                        for h in self._handlers:
                            try:
                                await h(msg)
                            except Exception as e:
                                logger.warning("Handler error: %s", e)
            except asyncio.CancelledError:
                break
            except Exception as e:
                self.connected = False
                self.last_error = str(e)
                logger.warning("Bybit WS error: %s; reconnecting in %.1fs", e, backoff)
                await asyncio.sleep(backoff)
                backoff = min(backoff * 1.8, 30.0)
            finally:
                self.connected = False


bybit_stream = BybitPublicStream()
