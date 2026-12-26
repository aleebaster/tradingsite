import { useEffect, useState } from "react";
import { apiGet } from "@/lib/api";

interface Props {
  symbol: string;
  category: string;
  lastUpdate: number | null;
}

export default function StatusBar({ symbol, category, lastUpdate }: Props) {
  const [status, setStatus] = useState<any>(null);
  useEffect(() => {
    const load = async () => {
      try {
        setStatus(await apiGet("/health"));
      } catch {
        setStatus(null);
      }
    };
    load();
    const id = setInterval(load, 30000);
    return () => clearInterval(id);
  }, []);

  const services = status?.services || {};
  return (
    <div className="h-7 border-t border-border bg-panel flex items-center px-3 gap-4 text-xs text-muted">
      <span>{symbol} · {category}</span>
      <span>Backend: <b className={services.backend === "ok" ? "text-up" : "text-down"}>{services.backend || "—"}</b></span>
      <span>Bybit WS: <b className={services.bybit_ws === "connected" ? "text-up" : "text-down"}>{services.bybit_ws || "—"}</b></span>
      <span>DB: <b className={services.database === "connected" ? "text-up" : "text-down"}>{services.database || "—"}</b></span>
      <span>Останнє оновлення: {lastUpdate ? new Date(lastUpdate).toLocaleTimeString() : "—"}</span>
    </div>
  );
}
