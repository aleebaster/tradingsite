import { useEffect, useState } from "react";
import { apiGet } from "@/lib/api";

export default function ScreensPage() {
  const [symbol] = useState("NEARUSDT");
  const [category] = useState("linear");
  const [data, setData] = useState<any>(null);
  const [ob, setOb] = useState<any>(null);
  const [pressure, setPressure] = useState<any>(null);

  const load = async () => {
    try {
      const [k, o, p] = await Promise.all([
        apiGet(`/market/klines?symbol=${symbol}&interval=5&limit=60&category=${category}`),
        apiGet(`/market/orderbook?symbol=${symbol}&limit=50&category=${category}`),
        apiGet(`/pressure?symbol=${symbol}&category=${category}`),
      ]);
      setData(k);
      setOb(o);
      setPressure(p);
    } catch {
      // ignore
    }
  };

  useEffect(() => { load(); const id = setInterval(load, 20000); return () => clearInterval(id); }, [symbol, category]);

  const bids = ob?.bids || [];
  const asks = ob?.asks || [];
  const totalBid = bids.reduce((s: number, b: any) => s + parseFloat(b[1]), 0);
  const totalAsk = asks.reduce((s: number, a: any) => s + parseFloat(a[1]), 0);

  return (
    <div className="h-full overflow-auto p-4 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
      <Card title="1. Теплова карта ліквідності стакана">
        <div className="text-xs space-y-1">
          {bids.slice(0, 8).map((b: any, i: number) => (
            <div key={i} className="flex justify-between">
              <span className="text-up">{parseFloat(b[0]).toFixed(4)}</span>
              <span style={{ width: `${Math.min(100, parseFloat(b[1]) * 2)}px` }} className="bg-up/40 h-2 inline-block" />
            </div>
          ))}
        </div>
      </Card>
      <Card title="2. Кластери ліквідацій">
        <div className="text-xs text-muted">
          Історичні ліквідації Bybit обмежені. Використовуються лише доступні дані. Значення не вигадуються.
        </div>
      </Card>
      <Card title="3. Спотовий обсяг та дельта">
        <div className="text-xs">Свічок: {data?.candles?.length || 0}</div>
        <div className="text-xs text-muted">Оновлення кожні 20с</div>
      </Card>
      <Card title="4. Ф'ючерсний обсяг та дельта">
        <div className="text-xs">Bid обсяг: {totalBid.toFixed(2)}</div>
        <div className="text-xs">Ask обсяг: {totalAsk.toFixed(2)}</div>
      </Card>
      <Card title="5. Open Interest і Funding Rate">
        <div className="text-xs">Funding: {pressure?.funding_rate ?? "—"} </div>
        <div className="text-xs">OI зміна: {pressure?.oi_change_pct ?? "—"}%</div>
      </Card>
      <Card title="6. Співвідношення покупців та продавців">
        <div className="text-xs">Bid/Ask: {(totalBid / (totalBid + totalAsk || 1) * 100).toFixed(1)}% / {(totalAsk / (totalBid + totalAsk || 1) * 100).toFixed(1)}%</div>
        <div className="text-xs mt-1">Тиск: {pressure?.score} — {pressure?.label}</div>
      </Card>
    </div>
  );
}

function Card({ title, children }: { title: string; children: any }) {
  return (
    <div className="bg-panel border border-border rounded p-3">
      <div className="text-sm font-semibold mb-2">{title}</div>
      {children}
      <div className="text-[10px] text-muted mt-2">Оновлено: {new Date().toLocaleTimeString()}</div>
    </div>
  );
}
