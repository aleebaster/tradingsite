import { useEffect, useState } from "react";
import { apiGet, apiPost } from "@/lib/api";

export default function SettingsPage() {
  const [health, setHealth] = useState<any>(null);
  const [cfg, setCfg] = useState<any>(null);
  const [pairs, setPairs] = useState<any[]>([]);
  const [newPair, setNewPair] = useState("");

  const load = async () => {
    try {
      setHealth(await apiGet("/health"));
      setCfg(await apiGet("/settings"));
      setPairs((await apiGet("/settings/pairs")).pairs || []);
    } catch {
      // ignore
    }
  };

  useEffect(() => { load(); }, []);

  const addPair = async () => {
    if (!newPair.trim()) return;
    await apiPost("/settings/pairs", { symbol: newPair.trim().toUpperCase(), category: "linear", enabled: true });
    setNewPair("");
    load();
  };

  return (
    <div className="h-full overflow-auto p-4 space-y-4">
      <h2 className="text-lg font-semibold">Налаштування</h2>

      <div className="bg-panel border border-border rounded p-4">
        <div className="text-sm font-semibold mb-2">Стан сервісів</div>
        <div className="grid grid-cols-2 md:grid-cols-5 gap-2 text-xs">
          {health && Object.entries(health.services).map(([k, v]) => (
            <div key={k} className="bg-bg rounded p-2">
              <div className="text-muted">{k}</div>
              <div className={(v === "ok" || v === "connected") ? "text-up" : "text-down"}>{String(v)}</div>
            </div>
          ))}
        </div>
      </div>

      <div className="bg-panel border border-border rounded p-4 text-sm">
        <div className="font-semibold mb-2">Bybit (читання даних)</div>
        <div className="text-xs text-muted">Testnet: {cfg?.bybit?.testnet ? "так" : "ні"}</div>
        <div className="text-xs text-muted">Категорія: {cfg?.bybit?.category}</div>
        <div className="text-xs text-muted">Символ: {cfg?.bybit?.symbol}</div>
        <div className="text-xs text-muted mt-2">API-ключі задаються лише через змінні середовища на сервері. Фронтенд їх не бачить. Ордери не відправляються.</div>
      </div>

      <div className="bg-panel border border-border rounded p-4 text-sm">
        <div className="font-semibold mb-2">Торгові пари для сканування</div>
        <div className="flex gap-2 mb-2">
          <input value={newPair} onChange={(e) => setNewPair(e.target.value)} placeholder="Напр. ADAUSDT" className="bg-bg border border-border rounded px-2 py-1 text-sm" />
          <button onClick={addPair} className="px-3 py-1 text-xs rounded bg-up text-black">Додати</button>
        </div>
        <div className="text-xs space-y-1">
          {pairs.map((p: any) => <div key={p.id}>{p.symbol} ({p.category})</div>)}
          {pairs.length === 0 && <div className="text-muted">Список порожній (база може бути недоступна).</div>}
        </div>
      </div>

      <div className="bg-panel border border-border rounded p-4 text-sm">
        <div className="font-semibold mb-2">Таймфрейми</div>
        <div className="text-xs text-muted">{(cfg?.timeframes || []).join(", ")}</div>
      </div>
    </div>
  );
}
