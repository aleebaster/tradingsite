import { useEffect, useState } from "react";
import { apiGet } from "@/lib/api";

export default function RadarPage() {
  const [category, setCategory] = useState("linear");
  const [symbols, setSymbols] = useState("NEARUSDT,BTCUSDT,ETHUSDT,SOLUSDT,XRPUSDT");
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const scan = async () => {
    setLoading(true);
    try {
      setData(await apiGet(`/radar?symbols=${encodeURIComponent(symbols)}&category=${category}`));
    } catch {
      // ignore
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { scan(); }, []);

  return (
    <div className="h-full overflow-auto p-4 space-y-3">
      <div className="flex gap-2 items-center flex-wrap">
        <input value={symbols} onChange={(e) => setSymbols(e.target.value)} className="bg-panel border border-border rounded px-2 py-1 text-sm flex-1 min-w-[200px]" />
        <select value={category} onChange={(e) => setCategory(e.target.value)} className="bg-panel border border-border rounded px-2 py-1 text-sm">
          <option value="linear">Linear</option>
          <option value="spot">Spot</option>
        </select>
        <button onClick={scan} className="px-3 py-1 text-xs rounded bg-up text-black">{loading ? "Сканування…" : "Сканувати"}</button>
      </div>
      <div className="text-xs text-muted">Проскановано: {data?.scanned_at ? new Date(data.scanned_at * 1000).toLocaleTimeString() : "—"}</div>
      <div className="space-y-2">
        {(data?.signals || []).length === 0 && <div className="text-muted text-sm">Сигналів поки немає (немає достатнього підтвердження).</div>}
        {(data?.signals || []).map((s: any, i: number) => (
          <div key={i} className="bg-panel border border-border rounded p-3 text-sm">
            <div className="flex justify-between">
              <span className="font-semibold">{s.symbol} · {s.direction.toUpperCase()}</span>
              <span className={`text-xs ${s.risk_level === "high" ? "text-down" : "text-muted"}`}>{s.risk_level}</span>
            </div>
            <div className="text-xs text-muted mt-1">Ціна: {s.price} · Тиск: {s.pressure} · {s.pressure_label}</div>
            <div className="text-xs mt-1">{s.reason}</div>
            <div className="text-xs text-muted mt-1">Статус: {s.status}</div>
          </div>
        ))}
      </div>
      <div className="text-xs text-muted">
        Сигнали створюються лише при достатньому підтвердженні. Не є гарантією прибутку.
      </div>
    </div>
  );
}
