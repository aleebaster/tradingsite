"""Liquidar Pressure Index: 0..100 composite market-pressure score.

Components combine orderbook imbalance (spot + futures), trade delta, aggressive
buy/sell delta, bid/ask ratio, funding, open interest change, liquidations and
price momentum. Higher values indicate stronger buyer pressure.
"""
from typing import Optional

WEIGHTS = {
    "spot_imbalance": 0.12,
    "futures_imbalance": 0.14,
    "volume_delta": 0.12,
    "aggressive_delta": 0.14,
    "bid_ask_ratio": 0.10,
    "funding": 0.08,
    "open_interest": 0.10,
    "liquidations": 0.08,
    "liquidity_change": 0.06,
    "price_momentum": 0.06,
}


def _clamp(value: float, low: float = -1.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def _imbalance(bids: list[list[str]], asks: list[list[str]]) -> float:
    bid_vol = sum(float(b[1]) for b in bids[:25])
    ask_vol = sum(float(a[1]) for a in asks[:25])
    total = bid_vol + ask_vol
    if total <= 0:
        return 0.0
    return _clamp((bid_vol - ask_vol) / total)


def calculate_pressure(
    spot_book: Optional[dict] = None,
    futures_book: Optional[dict] = None,
    trades: Optional[list[dict]] = None,
    funding_rate: Optional[float] = None,
    oi_change_pct: Optional[float] = None,
    liquidations_buy_usd: float = 0.0,
    liquidations_sell_usd: float = 0.0,
    liquidity_change_bps: Optional[float] = None,
    price_change_pct: Optional[float] = None,
) -> dict:
    components = []

    def add(name: str, raw: float, note: str, ts: Optional[float] = None) -> None:
        w = WEIGHTS[name]
        contribution = raw * w * 50.0  # map [-1,1] to [-50,50] scaled by weight
        components.append({
            "key": name,
            "value": round(raw, 4),
            "weight": w,
            "impact": round(contribution, 2),
            "direction": "bullish" if raw > 0.05 else "bearish" if raw < -0.05 else "neutral",
            "note": note,
            "updated_at": ts,
        })

    # 1-2. Orderbook imbalance
    if spot_book:
        raw = _imbalance(spot_book.get("b", []), spot_book.get("a", []))
    else:
        raw = 0.0
    add("spot_imbalance", raw, "Дисбаланс спотового стакана")

    if futures_book:
        raw = _imbalance(futures_book.get("b", []), futures_book.get("a", []))
    else:
        raw = 0.0
    add("futures_imbalance", raw, "Дисбаланс ф'ючерсного стакана")

    # 3-4. Trade delta
    buy_vol = sell_vol = 0.0
    if trades:
        for t in trades:
            vol = float(t.get("size", 0))
            if str(t.get("side", "")).lower() == "buy":
                buy_vol += vol
            else:
                sell_vol += vol
    total = buy_vol + sell_vol
    delta = (buy_vol - sell_vol) / total if total > 0 else 0.0
    add("volume_delta", _clamp(delta), "Дельта обсягу торгів")
    add("aggressive_delta", _clamp(delta * 1.2), "Дельта агресивних покупок/продажів")

    # 5. Bid/ask ratio
    if futures_book:
        bid_vol = sum(float(b[1]) for b in futures_book.get("b", [])[:25])
        ask_vol = sum(float(a[1]) for a in futures_book.get("a", [])[:25])
        ratio = (bid_vol - ask_vol) / (bid_vol + ask_vol) if (bid_vol + ask_vol) else 0.0
    else:
        ratio = 0.0
    add("bid_ask_ratio", _clamp(ratio), "Співвідношення Bid/Ask")

    # 6. Funding rate: positive funding = longs crowded (bearish contrarian)
    funding_component = 0.0 if funding_rate is None else _clamp(-funding_rate * 1000)
    add("funding", funding_component, "Funding Rate (контр-сигнал)")

    # 7. Open interest change
    oi_component = 0.0 if oi_change_pct is None else _clamp(oi_change_pct / 5.0)
    add("open_interest", oi_component, "Зміна Open Interest")

    # 8. Liquidations
    liq_total = liquidations_buy_usd + liquidations_sell_usd
    if liq_total > 0:
        liq_component = _clamp((liquidations_sell_usd - liquidations_buy_usd) / liq_total)
    else:
        liq_component = 0.0
    add("liquidations", liq_component, "Ліквідації (short squeeze / long flush)")

    # 9. Liquidity change
    liq_change_component = 0.0 if liquidity_change_bps is None else _clamp(liquidity_change_bps / 50.0)
    add("liquidity_change", liq_change_component, "Зміни ліквідності")

    # 10. Price momentum
    mom_component = 0.0 if price_change_pct is None else _clamp(price_change_pct / 2.0)
    add("price_momentum", mom_component, "Підтвердження ціновою динамікою")

    score = 50.0 + sum(c["impact"] for c in components)
    score = max(0.0, min(100.0, score))

    if score <= 20:
        label = "Сильний тиск продавців"
    elif score <= 40:
        label = "Переважають продавці"
    elif score <= 59:
        label = "Баланс"
    elif score <= 79:
        label = "Переважають покупці"
    else:
        label = "Сильний тиск покупців"

    return {
        "score": round(score, 1),
        "label": label,
        "components": components,
    }
