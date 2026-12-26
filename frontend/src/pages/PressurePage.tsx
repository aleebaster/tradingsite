import { useEffect, useState } from "react";
import { apiGet } from "@/lib/api";
import { SYMBOLS } from "@/lib/api";

export default function PressurePage() {
  const [symbol, setSymbol] = useState("NEARUSDT");
  const [category, setCategory] = useState("linear");
  const [data, setData] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  const load = async () => {
    try {
      setError(null);
      setData(await apiGet(`/pressure?symbol=${symbol}&category=${category}`));
    } catch (e: any) {
      setError(e.message);
    }
  };

  useEffect(() => { load(); }, [symbol, category]);

  const score = data?.score ?? 0;
  const color = score >= 60 ? "#00c087" : score <= 40 ? "#ff4d4f" : "#848e9c";

  return (
    <div className="h-full overflow-auto p-4 space-y-4">
      <div className="flex gap-2 items-center">
        <select value={symbol} onChange={(e) => setSymbol(e.target.value)} className="bg-panel border border-border rounded px-2 py-1 text-sm">
          {SYMBOLS.map((s) => <option key={s} value={s}>{s}</option>)}
        </select>
        <select value={category} onChange={(e) => setCategory(e.target.value)} className="bg-panel border border-border rounded px-2 py-1 text-sm">
          <option value="linear">Linear</option>
          <option value="spot">Spot</option>
        </select>
        <button onClick={load} className="px-3 py-1 text-xs rounded bg-panel border border-border text-muted hover:text-white">Оновити</button>
        {error && <span className="text-xs text-down">{error}</span>}
      </div>

      <div className="bg-panel border border-border rounded p-4">
        <div className="text-sm text-muted mb-2">Liquidar Pressure Index</div>
        <div className="flex items-center gap-4">
          <div className="text-5xl font-bold" style={{ color }}>{score}</div>
          <div>
            <div className="text-lg">{data?.label || "—"}</div>
            <div className="text-xs text-muted">0–20 сильний продаж · 80–100 сильна покупка</div>
          </div>
        </div>
        <div className="mt-3 h-3 rounded bg-bg overflow-hidden">
          <div className="h-full" style={{ width: `${score}%`, background: color }} />
        </div>
      </div>

      <div className="bg-panel border border-border rounded p-4">
        <div className="text-sm font-semibold mb-2">Компоненти</div>
        <table className="w-full text-xs">
          <thead>
            <tr className="text-muted border-b border-border">
              <th className="text-left py-1">Компонент</th>
              <th className="text-right py-1">Значення</th>
              <th className="text-right py-1">Вага</th>
              <th className="text-right py-1">Вплив</th>
              <th className="text-left py-1 pl-2">Напрямок</th>
            </tr>
          </thead>
          <tbody>
            {(data?.components || []).map((c: any) => (
              <tr key={c.key} className="border-b border-border/40">
                <td className="py-1">{c.note}</td>
                <td className="text-right">{c.value}</td>
                <td className="text-right">{(c.weight * 100).toFixed(0)}%</td>
                <td className={`text-right ${c.impact > 0 ? "text-up" : c.impact < 0 ? "text-down" : "text-muted"}`}>{c.impact}</td>
                <td className="pl-2">{c.direction}</td>
              </tr>
            ))}
          </tbody>
        </table>
        <div className="text-xs text-muted mt-2">
          Індекс не є гарантованим прогнозом ціни.
        </div>
      </div>
    </div>
  );
}
