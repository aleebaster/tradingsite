import { useEffect, useState } from "react";
import { apiGet } from "@/lib/api";

export default function EtfPage() {
  const [data, setData] = useState<any>(null);
  useEffect(() => { apiGet("/etf").then(setData).catch(() => setData(null)); }, []);

  return (
    <div className="h-full overflow-auto p-4 space-y-3">
      <h2 className="text-lg font-semibold">ETF Radar</h2>
      <div className="bg-panel border border-border rounded p-4 text-sm">
        <div className="text-muted mb-2">Джерело: {data?.source || "—"}</div>
        <div className="text-muted mb-2">Статус: {data?.status || "—"}</div>
        <div>{data?.message}</div>
        <div className="text-xs text-muted mt-3">Останнє оновлення: {data?.last_update || "недоступно"}</div>
        <div className="text-xs text-muted">Періоди: 3 / 7 / 10 сесій</div>
      </div>
      <div className="text-xs text-muted">
        Безкоштовне джерело не гарантує актуальних даних. Значення не вигадуються.
      </div>
    </div>
  );
}
