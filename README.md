# RateShield

RateShield is a full-stack rate limiter project with a FastAPI backend and a React dashboard for monitoring traffic, blocked requests, endpoint hot spots, and abuse-score trends.

## Features

- API client creation with generated API keys
- Per-endpoint rate-limit rules
- Multiple algorithms: fixed window, sliding window, and token bucket
- Temporary blocking for repeated abuse
- Analytics dashboard for blocked traffic and endpoint activity

## Tech Stack

- Backend: FastAPI, SQLAlchemy, Alembic, Redis
- Frontend: React, Vite

## Project Structure

```text
backend/   FastAPI app, models, services, and migrations
frontend/  React dashboard
```

## Environment Variables

Create a `backend/.env` file with:

```env
DATABASE_URL=postgresql://USER:PASSWORD@localhost:5432/rateshield
REDIS_URL=redis://localhost:6379/0
```

## Run Locally

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

The backend runs on `http://127.0.0.1:8000`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The frontend runs on `http://127.0.0.1:5173`.

If needed, set `VITE_API_BASE_URL` to point at your backend.

## Main Endpoints

- `POST /clients` to create an API client
- `POST /rules` to create a rate-limit rule
- `POST /check` to evaluate whether a request should be allowed
- `GET /analytics/dashboard-data` to power the dashboard

## Status

This repository contains the current RateShield implementation and excludes local dependencies, caches, and legacy scratch files from version control.
