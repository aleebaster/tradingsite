const API_BASE = import.meta.env.VITE_API_BASE || import.meta.env.VITE_BASE_URL || "/api";

export async function apiGet<T = any>(path: string): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`);
  if (!res.ok) throw new Error(`API ${res.status}`);
  return res.json();
}

export async function apiPost<T = any>(path: string, body: any): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) throw new Error(`API ${res.status}`);
  return res.json();
}

export function wsUrl(): string {
  const env = import.meta.env.VITE_WS_URL;
  if (env) return env;
  const proto = window.location.protocol === "https:" ? "wss:" : "ws:";
  return `${proto}//${window.location.host}/ws`;
}

export interface Candle {
  time: number;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

export interface PressureComponent {
  key: string;
  value: number;
  weight: number;
  impact: number;
  direction: "bullish" | "bearish" | "neutral";
  note: string;
  updated_at: number | null;
}

export interface PressureResult {
  score: number;
  label: string;
  components: PressureComponent[];
  symbol: string;
  category: string;
  updated_at: number;
  funding_rate: number | null;
  oi_change_pct: number | null;
  price_change_pct: number | null;
}

export interface Signal {
  symbol: string;
  category: string;
  direction: "long" | "short";
  price: number | null;
  pressure: number;
  pressure_label: string;
  risk_level: string;
  status: string;
  reason: string;
  updated_at: number;
}

export const TIMEFRAMES: { label: string; value: string }[] = [
  { label: "1м", value: "1" },
  { label: "5м", value: "5" },
  { label: "15м", value: "15" },
  { label: "1г", value: "60" },
  { label: "4г", value: "240" },
  { label: "1д", value: "D" },
];

export const SYMBOLS = ["NEARUSDT", "BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT"];
