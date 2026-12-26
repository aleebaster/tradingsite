import { useState } from "react";
import { useWebSocket } from "@/hooks/useWebSocket";

export default function LivePage() {
  const [msgs, setMsgs] = useState<any[]>([]);
  const { connected } = useWebSocket((m) => {
    setMsgs((prev) => [m, ...prev].slice(0, 50));
  });

  return (
    <div className="h-full overflow-auto p-4 space-y-2">
      <div className="flex items-center gap-2">
        <h2 className="text-lg font-semibold">Live</h2>
        <span className={`text-xs ${connected ? "text-up" : "text-down"}`}>{connected ? "Підключено" : "Відключено"}</span>
      </div>
      <div className="text-xs text-muted">Останні 50 повідомлень WebSocket</div>
      <div className="space-y-1">
        {msgs.map((m, i) => (
          <div key={i} className="bg-panel border border-border rounded p-2 text-xs font-mono break-all">
            {JSON.stringify(m).slice(0, 300)}
          </div>
        ))}
        {msgs.length === 0 && <div className="text-muted text-sm">Очікування даних…</div>}
      </div>
    </div>
  );
}
