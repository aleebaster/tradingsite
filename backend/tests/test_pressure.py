from app.analytics.pressure import calculate_pressure


def test_pressure_bounds():
    res = calculate_pressure()
    assert 0 <= res["score"] <= 100
    assert len(res["components"]) == 10


def test_pressure_bullish():
    book = {"b": [["10", "100"]], "a": [["10.1", "10"]]}
    res = calculate_pressure(futures_book=book)
    assert res["score"] >= 50
