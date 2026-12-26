-- Initial schema for Liquidar Lab analytics platform
CREATE TABLE IF NOT EXISTS trading_pairs (
    id SERIAL PRIMARY KEY,
    symbol TEXT NOT NULL,
    category TEXT NOT NULL DEFAULT 'linear',
    enabled BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (symbol, category)
);

CREATE TABLE IF NOT EXISTS signals (
    id SERIAL PRIMARY KEY,
    symbol TEXT NOT NULL,
    category TEXT NOT NULL DEFAULT 'linear',
    timeframe TEXT NOT NULL,
    direction TEXT NOT NULL,
    price DOUBLE PRECISION NOT NULL,
    status TEXT NOT NULL DEFAULT 'new',
    reason TEXT,
    confidence DOUBLE PRECISION,
    risk_level TEXT,
    stop_loss DOUBLE PRECISION,
    take_profit DOUBLE PRECISION,
    risk_reward DOUBLE PRECISION,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS levels (
    id SERIAL PRIMARY KEY,
    symbol TEXT NOT NULL,
    category TEXT NOT NULL DEFAULT 'linear',
    side TEXT NOT NULL,
    price DOUBLE PRECISION NOT NULL,
    liquidity DOUBLE PRECISION,
    liquidity_usd DOUBLE PRECISION,
    orders_count INTEGER,
    reliability DOUBLE PRECISION,
    first_seen TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    last_seen TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS events (
    id SERIAL PRIMARY KEY,
    symbol TEXT NOT NULL,
    category TEXT NOT NULL DEFAULT 'linear',
    event_type TEXT NOT NULL,
    payload JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS user_settings (
    id SERIAL PRIMARY KEY,
    key TEXT NOT NULL UNIQUE,
    value JSONB NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS backtest_runs (
    id SERIAL PRIMARY KEY,
    symbol TEXT NOT NULL,
    timeframe TEXT NOT NULL,
    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    finished_at TIMESTAMPTZ,
    total_trades INTEGER,
    win_rate DOUBLE PRECISION,
    profit_factor DOUBLE PRECISION,
    avg_rr DOUBLE PRECISION,
    max_drawdown DOUBLE PRECISION,
    net_result DOUBLE PRECISION
);

CREATE INDEX IF NOT EXISTS idx_signals_symbol_created ON signals(symbol, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_events_symbol_created ON events(symbol, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_levels_symbol_side ON levels(symbol, side);
