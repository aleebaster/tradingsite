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

## Disclaimer

This platform is analytics-only. It never places, closes or cancels orders and never uses withdraw permissions. Signals are not guaranteed predictions.
