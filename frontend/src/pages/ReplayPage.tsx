export default function ReplayPage() {
  return (
    <div className="h-full overflow-auto p-4 space-y-3">
      <h2 className="text-lg font-semibold">Replay / Backtesting</h2>
      <div className="bg-panel border border-border rounded p-4 text-sm space-y-2">
        <div>Режим Replay дозволяє переглядати історичні свічки та сигнали.</div>
        <div className="text-muted text-xs">
          Повний backtesting без look-ahead bias та метрики (win rate, profit factor, max drawdown) знаходяться в розробці.
          Дані завантажуються через /api/market/klines. Не показуємо результати як гарантію прибутковості.
        </div>
      </div>
    </div>
  );
}
