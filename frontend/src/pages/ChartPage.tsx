import { useEffect, useRef, useState } from "react";
import { createChart, ColorType, IChartApi, ISeriesApi } from "lightweight-charts";
import { apiGet } from "@/lib/api";
import { TIMEFRAMES, SYMBOLS, Candle } from "@/lib/api";
import RightPanel from "@/components/RightPanel";
import StatusBar from "@/components/StatusBar";

export default function ChartPage() {
  const chartRef = useRef<HTMLDivElement>(null);
  const chart = useRef<IChartApi | null>(null);
  const candleSeries = useRef<ISeriesApi<"Candlestick"> | null>(null);
  const volumeSeries = useRef<ISeriesApi<"Histogram"> | null>(null);

  const [symbol, setSymbol] = useState("NEARUSDT");
  const [category, setCategory] = useState("linear");
  const [timeframe, setTimeframe] = useState("15");

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [lastUpdate, setLastUpdate] = useState<number | null>(null);

  const load = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await apiGet(`/market/klines?symbol=${symbol}&interval=${timeframe}&limit=300&category=${category}`);
      const cs: Candle[] = data.candles;
      if (candleSeries.current) {
        candleSeries.current.setData(cs.map((c) => ({ time: c.time as any, open: c.open, high: c.high, low: c.low, close: c.close })));
      }
      if (volumeSeries.current) {
        volumeSeries.current.setData(cs.map((c) => ({ time: c.time as any, value: c.volume, color: c.close >= c.open ? "#00c08755" : "#ff4d4f55" })));
      }
      setLastUpdate(Date.now());
    } catch (e: any) {
      setError(e.message || "Помилка завантаження");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [symbol, category, timeframe]);

  useEffect(() => {
    if (!chartRef.current) return;
    const c = createChart(chartRef.current, {
      layout: { background: { type: ColorType.Solid, color: "#0b0e11" }, textColor: "#e6e8ea" },
      grid: { vertLines: { color: "#1f2630" }, horzLines: { color: "#1f2630" } },
      rightPriceScale: { borderColor: "#1f2630" },
      timeScale: { borderColor: "#1f2630", timeVisible: true },
      width: chartRef.current.clientWidth,
      height: chartRef.current.clientHeight,
    });
    candleSeries.current = c.addCandlestickSeries({
      upColor: "#00c087", downColor: "#ff4d4f", borderVisible: false, wickUpColor: "#00c087", wickDownColor: "#ff4d4f",
    });
    volumeSeries.current = c.addHistogramSeries({ priceFormat: { type: "volume" }, priceScaleId: "" });
    volumeSeries.current.priceScale().applyOptions({ scaleMargins: { top: 0.8, bottom: 0 } });
    chart.current = c;
    const ro = new ResizeObserver(() => {
      if (chartRef.current && chart.current) {
        chart.current.applyOptions({ width: chartRef.current.clientWidth, height: chartRef.current.clientHeight });
      }
    });
    ro.observe(chartRef.current);
    return () => {
      ro.disconnect();
      c.remove();
      chart.current = null;
    };
  }, []);

  return (
    <div className="h-full flex flex-col">
      <div className="flex items-center gap-2 px-3 py-2 border-b border-border bg-panel flex-wrap">
        <select value={symbol} onChange={(e) => setSymbol(e.target.value)} className="bg-bg border border-border rounded px-2 py-1 text-sm">
          {SYMBOLS.map((s) => <option key={s} value={s}>{s}</option>)}
        </select>
        <select value={category} onChange={(e) => setCategory(e.target.value)} className="bg-bg border border-border rounded px-2 py-1 text-sm">
          <option value="linear">Linear (USDT perp)</option>
          <option value="spot">Spot</option>
        </select>
        <div className="flex gap-1">
          {TIMEFRAMES.map((tf) => (
            <button key={tf.value} onClick={() => setTimeframe(tf.value)}
              className={`px-2 py-1 text-xs rounded ${timeframe === tf.value ? "bg-up text-black" : "bg-bg border border-border text-muted hover:text-white"}`}>
              {tf.label}
            </button>
          ))}
        </div>
        <button onClick={load} className="px-3 py-1 text-xs rounded bg-bg border border-border text-muted hover:text-white">Оновити</button>
        {loading && <span className="text-xs text-muted">Завантаження…</span>}
        {error && <span className="text-xs text-down">{error}</span>}
      </div>
      <div className="flex-1 flex min-h-0">
        <div ref={chartRef} className="flex-1 min-w-0" />
        <RightPanel symbol={symbol} category={category} lastUpdate={lastUpdate} />
      </div>
      <StatusBar symbol={symbol} category={category} lastUpdate={lastUpdate} />
    </div>
  );
}
