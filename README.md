# Liquidar Lab — Bybit Trading Analytics Platform

A real-time cryptocurrency futures analytics terminal for Bybit. Built as a custom product inspired by Liquidar Lab functionality.

## Stack

- **Frontend**: React + TypeScript + Vite + Tailwind CSS + Lightweight Charts (Vercel)
- **Backend**: Python FastAPI + WebSocket relay + Bybit V5 API (Render)
- **Database**: Neon PostgreSQL
- **CI/CD**: GitHub Actions

## Quick start

### Frontend

```bash
cd frontend
npm install
npm run dev
```

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Environment variables

See `.env.example` files in `frontend/` and `backend/`.

## Deploy

### Backend (Render)
1. Create a Web Service from this repo, Dockerfile at `backend/Dockerfile`.
2. Set env vars: `BYBIT_API_KEY`, `BYBIT_API_SECRET`, `BYBIT_TESTNET=true`, `BYBIT_CATEGORY=linear`, `BYBIT_SYMBOL=NEARUSDT`, `DATABASE_URL`, `CORS_ORIGINS`.
3. Health check path: `/api/health`.

### Frontend (Vercel)
1. Import the repo; build command `cd frontend && npm install && npm run build`; output `frontend/dist`.
2. Set `VITE_API_BASE` to your Render URL + `/api` (or use rewrites).

### Database (Neon)
1. Create a free project at https://console.neon.tech.
2. Copy the connection string into Render `DATABASE_URL`.
3. Migrations run automatically on backend startup.

## Disclaimer

This platform is analytics-only. It never places, closes or cancels orders and never uses withdraw permissions. Signals are not guaranteed predictions.
