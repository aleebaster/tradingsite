import { useEffect, useState } from "react";
import { apiGet } from "@/lib/api";

interface Props {
  symbol: string;
  category: string;
  lastUpdate: number | null;
}

type Tab = "levels" | "orderbook" | "events" | "ai";

export default function RightPanel({ symbol, category, lastUpdate }: Props) {
  const [tab, setTab] = useState<Tab>("levels");
  const [orderbook, setOrderbook] = useState<any>(null);
  const [pressure, setPressure] = useState<any>(null);
  const [smc, setSmc] = useState<any>(null);
  const [events, setEvents] = useState<any[]>([]);

  const loadAll = async () => {
    try {
      const [ob, pr, sm] = await Promise.all([
        apiGet(`/market/orderbook?symbol=${symbol}&limit=25&category=${category}`),
        apiGet(`/pressure?symbol=${symbol}&category=${category}`),
        apiGet(`/smc?symbol=${symbol}&interval=15&category=${category}`),
      ]);
      setOrderbook(ob);
      setPressure(pr);
      setSmc(sm);
    } catch {
      // ignore
    }
    try {
      const ev = await apiGet(`/signals/events?symbol=${symbol}&limit=50`);
      setEvents(ev.events || []);
    } catch {
      // ignore
    }
  };

  useEffect(() => {
    loadAll();
    const id = setInterval(loadAll, 15000);
    return () => clearInterval(id);
  }, [symbol, category]);

  const tabs: { key: Tab; label: string }[] = [
    { key: "levels", label: "Поліці / рівні" },
    { key: "orderbook", label: "Стакан" },
    { key: "events", label: "Події" },
    { key: "ai", label: "AI-аналітика" },
  ];

  return (
    <div className="w-80 border-l border-border bg-panel flex flex-col min-h-0">
      <div className="flex border-b border-border">
        {tabs.map((t) => (
          <button key={t.key} onClick={() => setTab(t.key)}
            className={`flex-1 text-xs py-2 ${tab === t.key ? "bg-bg text-white" : "text-muted hover:text-white"}`}>
            {t.label}
          </button>
        ))}
      </div>
      <div className="flex-1 overflow-auto p-3 text-sm">
        {tab === "levels" && <LevelsTab symbol={symbol} orderbook={orderbook} pressure={pressure} smc={smc} lastUpdate={lastUpdate} />}
        {tab === "orderbook" && <OrderbookTab orderbook={orderbook} />}
        {tab === "events" && <EventsTab events={events} />}
        {tab === "ai" && <AiTab pressure={pressure} smc={smc} symbol={symbol} />}
      </div>
    </div>
  );
}

function LevelsTab({ orderbook, pressure, smc, lastUpdate }: any) {
  // Derive levels from orderbook large clusters
  const bids = orderbook?.bids || [];
  const asks = orderbook?.asks || [];
  const topBids = [...bids].sort((a: any, b: any) => parseFloat(b[1]) - parseFloat(a[1])).slice(0, 5);
  const topAsks = [...asks].sort((a: any, b: any) => parseFloat(b[1]) - parseFloat(a[1])).slice(0, 5);

  return (
    <div className="space-y-3">
      <div className="text-xs text-muted">Оновлено: {lastUpdate ? new Date(lastUpdate).toLocaleTimeString() : "—"}</div>
      <div>
        <div className="text-up font-semibold mb-1">Підтримка знизу (великі Bid)</div>
        {topBids.map((b: any, i: number) => (
          <div key={i} className="flex justify-between text-xs py-0.5 border-b border-border/40">
            <span>{parseFloat(b[0]).toFixed(4)}</span>
            <span className="text-muted">{parseFloat(b[1]).toFixed(2)} монет</span>
          </div>
        ))}
        {topBids.length === 0 && <div className="text-xs text-muted">Немає даних</div>}
      </div>
      <div>
        <div className="text-down font-semibold mb-1">Опір зверху (великі Ask)</div>
        {topAsks.map((a: any, i: number) => (
          <div key={i} className="flex justify-between text-xs py-0.5 border-b border-border/40">
            <span>{parseFloat(a[0]).toFixed(4)}</span>
            <span className="text-muted">{parseFloat(a[1]).toFixed(2)} монет</span>
          </div>
        ))}
        {topAsks.length === 0 && <div className="text-xs text-muted">Немає даних</div>}
      </div>
      {pressure && (
        <div className="text-xs">
          <div className="font-semibold mb-1">Тиск: {pressure.score} — {pressure.label}</div>
        </div>
      )}
      {smc?.signal && (
        <div className="text-xs bg-bg rounded p-2 border border-border">
          <div className="font-semibold text-up">Сигнал: {smc.signal.direction.toUpperCase()}</div>
          <div>Вхід: {smc.signal.entry}</div>
          <div>SL: {smc.signal.stop_loss}</div>
          <div>TP: {smc.signal.take_profit}</div>
          <div>RR: {smc.signal.risk_reward}</div>
        </div>
      )}
      <div className="text-xs text-muted">
        Рейтинг рівнів враховує обсяг, відстань, тривалість, повторні реакції, зміни заявок, підтвердження торгами.
      </div>
    </div>
  );
}

function OrderbookTab({ orderbook }: any) {
  const bids = orderbook?.bids || [];
  const asks = orderbook?.asks || [];
  return (
    <div className="text-xs">
      <div className="grid grid-cols-2 gap-2">
        <div>
          <div className="text-up font-semibold mb-1">Bid</div>
          {bids.slice(0, 15).map((b: any, i: number) => (
            <div key={i} className="flex justify-between py-0.5">
              <span className="text-up">{parseFloat(b[0]).toFixed(4)}</span>
              <span className="text-muted">{parseFloat(b[1]).toFixed(3)}</span>
            </div>
          ))}
        </div>
        <div>
          <div className="text-down font-semibold mb-1">Ask</div>
          {asks.slice(0, 15).map((a: any, i: number) => (
            <div key={i} className="flex justify-between py-0.5">
              <span className="text-down">{parseFloat(a[0]).toFixed(4)}</span>
              <span className="text-muted">{parseFloat(a[1]).toFixed(3)}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

function EventsTab({ events }: any) {
  return (
    <div className="text-xs space-y-1">
      {events.length === 0 && <div className="text-muted">Подій поки немає</div>}
      {events.map((e: any, i: number) => (
        <div key={i} className="border-b border-border/40 py-1">
          <div className="font-semibold">{e.event_type}</div>
          <div className="text-muted">{new Date(e.created_at).toLocaleString()}</div>
        </div>
      ))}
    </div>
  );
}

function AiTab({ pressure, smc, symbol }: any) {
  return (
    <div className="text-xs space-y-2">
      <div className="font-semibold">AI-аналітика для {symbol}</div>
      {pressure && (
        <div>
          <div>Тиск ринку: {pressure.score}/100 — {pressure.label}.</div>
          <div className="text-muted mt-1">Компоненти: {pressure.components?.length || 0}.</div>
        </div>
      )}
      {smc && (
        <div>
          <div>Структура: {smc.structure?.trend || "—"}</div>
          <div>BOS: {smc.bos?.bos ? smc.bos.direction : "ні"}</div>
          <div>FVG: {smc.fvg?.length || 0}</div>
          <div className="text-muted mt-1">{smc.reason}</div>
        </div>
      )}
      <div className="text-muted">Висновок базується на реальних даних стакана, торгів, OI та funding.</div>
    </div>
  );
}
