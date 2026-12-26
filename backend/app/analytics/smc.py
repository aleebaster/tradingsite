"""Smart Money Concepts (SMC) signal detection.

Detects swing highs/lows, BOS/CHoCH, FVGs, liquidity sweeps and generates
entry signals with SL/TP/RR. No look-ahead: only uses closed candles.
"""
from typing import List, Dict, Any


def _pivot_highs(candles: List[dict], left: int = 3, right: int = 3) -> List[int]:
    res = []
    for i in range(left, len(candles) - right):
        hi = candles[i]["high"]
        if all(candles[i - k]["high"] < hi for k in range(1, left + 1)) and all(
            candles[i + k]["high"] < hi for k in range(1, right + 1)
        ):
            res.append(i)
    return res


def _pivot_lows(candles: List[dict], left: int = 3, right: int = 3) -> List[int]:
    res = []
    for i in range(left, len(candles) - right):
        lo = candles[i]["low"]
        if all(candles[i - k]["low"] > lo for k in range(1, left + 1)) and all(
            candles[i + k]["low"] > lo for k in range(1, right + 1)
        ):
            res.append(i)
    return res


def detect_structure(candles: List[dict]) -> Dict[str, Any]:
    highs = _pivot_highs(candles)
    lows = _pivot_lows(candles)
    last_high = highs[-1] if highs else None
    last_low = lows[-1] if lows else None
    trend = "neutral"
    if len(highs) >= 2 and len(lows) >= 2:
        hh = candles[highs[-1]]["high"] > candles[highs[-2]]["high"]
        hl = candles[lows[-1]]["low"] > candles[lows[-2]]["low"]
        lh = candles[highs[-1]]["high"] < candles[highs[-2]]["high"]
        ll = candles[lows[-1]]["low"] < candles[lows[-2]]["low"]
        if hh and hl:
            trend = "up"
        elif lh and ll:
            trend = "down"
    return {
        "trend": trend,
        "last_swing_high": last_high,
        "last_swing_low": last_low,
        "swing_highs": highs,
        "swing_lows": lows,
    }


def detect_fvg(candles: List[dict]) -> List[Dict[str, Any]]:
    fvgs = []
    for i in range(2, len(candles)):
        prev = candles[i - 2]
        cur = candles[i]
        # bullish FVG: gap between prev high and cur low
        if cur["low"] > prev["high"]:
            fvgs.append({"index": i, "type": "bullish", "top": cur["low"], "bottom": prev["high"]})
        # bearish FVG: gap between prev low and cur high
        if cur["high"] < prev["low"]:
            fvgs.append({"index": i, "type": "bearish", "top": prev["low"], "bottom": cur["high"]})
    return fvgs


def detect_sweep(candles: List[dict], level: float, side: str, lookback: int = 5) -> bool:
    """Did recent candles sweep a liquidity level?"""
    recent = candles[-lookback:]
    if side == "low":
        return any(c["low"] < level for c in recent)
    return any(c["high"] > level for c in recent)


def detect_bos(candles: List[dict], structure: Dict[str, Any]) -> Dict[str, Any]:
    if not candles:
        return {"bos": False, "direction": None}
    last = candles[-1]
    if structure["trend"] == "up" and structure["last_swing_high"] is not None:
        sh = candles[structure["last_swing_high"]]["high"]
        if last["close"] > sh:
            return {"bos": True, "direction": "bullish", "level": sh}
    if structure["trend"] == "down" and structure["last_swing_low"] is not None:
        sl = candles[structure["last_swing_low"]]["low"]
        if last["close"] < sl:
            return {"bos": True, "direction": "bearish", "level": sl}
    return {"bos": False, "direction": None}


def analyze_smc(candles: List[dict], min_rr: float = 2.0) -> Dict[str, Any]:
    if len(candles) < 30:
        return {"signal": None, "reason": "Недостатньо свічок для аналізу", "structure": None, "fvg": []}
    structure = detect_structure(candles)
    fvgs = detect_fvg(candles)
    bos = detect_bos(candles, structure)
    last = candles[-1]
    signal = None
    reason = "Умови не виконані"
    if bos["bos"]:
        direction = "long" if bos["direction"] == "bullish" else "short"
        # find nearest FVG aligned with direction
        aligned = [f for f in fvgs if (direction == "long" and f["type"] == "bullish") or (direction == "short" and f["type"] == "bearish")]
        if aligned:
            fvg = aligned[-1]
            sl = fvg["bottom"] if direction == "long" else fvg["top"]
            # TP: next liquidity ~ 2x risk beyond entry
            risk = abs(last["close"] - sl)
            tp = last["close"] + risk * min_rr if direction == "long" else last["close"] - risk * min_rr
            rr = (abs(tp - last["close"]) / risk) if risk > 0 else 0.0
            if rr >= min_rr:
                signal = {
                    "direction": direction,
                    "entry": last["close"],
                    "stop_loss": sl,
                    "take_profit": tp,
                    "risk_reward": round(rr, 2),
                    "timeframe": "5m",
                }
                reason = f"BOS {bos['direction']} + FVG підтверджено. RR={rr:.2f}"
    return {
        "signal": signal,
        "reason": reason,
        "structure": structure,
        "bos": bos,
        "fvg": fvgs[-5:],
    }
