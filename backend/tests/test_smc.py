import random

from app.analytics.smc import analyze_smc


def make_candles(n=60, trend=1):
    base = 100.0
    out = []
    for i in range(n):
        base += trend * 0.5 + random.uniform(-0.3, 0.3)
        out.append({
            "time": i,
            "open": base - 0.1,
            "high": base + 0.5,
            "low": base - 0.5,
            "close": base,
            "volume": 10 + random.random() * 5,
        })
    return out


def test_smc_runs():
    c = make_candles(60, 1)
    res = analyze_smc(c)
    assert "structure" in res
    assert res["structure"]["trend"] in ("up", "down", "neutral")


def test_smc_insufficient():
    res = analyze_smc([{"time": 1, "open": 1, "high": 1, "low": 1, "close": 1, "volume": 1}])
    assert res["signal"] is None
