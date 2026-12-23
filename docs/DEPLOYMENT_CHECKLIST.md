# SQL MASTERY — Deployment & Launch Checklist

## 1. Local Development (Neon Development Database — No Docker)
- [ ] Create a **separate** free Neon branch/database for local testing (do not share with production).
- [ ] Copy `.env.example` to **`e:\projects\apps\api\.env`** (never commit `.env`) and set `DATABASE_URL` to your Neon **development** connection string (`?sslmode=require`).
- [ ] Run Alembic migrations against the real PostgreSQL database:
  ```powershell
  Set-Location e:\projects\apps\api
  F:\dev\venv\Scripts\alembic.exe upgrade head
  F:\dev\venv\Scripts\alembic.exe downgrade base
  F:\dev\venv\Scripts\alembic.exe upgrade head
  ```
- [ ] Create your single owner account interactively (hidden password prompt):
  ```powershell
  F:\dev\venv\Scripts\python.exe scripts\create_owner.py
  ```
- [ ] Start FastAPI (`uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload`) and Next.js (`npm.cmd run dev` with `API_ORIGIN=http://127.0.0.1:8000`).

## 2. Frontend (Vercel)
- [ ] Import `https://github.com/25cseb52sanjay-coder/sql_mastery.git` into Vercel with **Root Directory** = `apps/web`.
- [ ] Set **`API_ORIGIN`** (server-side, **no trailing slash**) to `https://<your-render-service>.onrender.com`.
- [ ] Browser calls go to same-origin `/api/v1/*` and are proxied via `next.config.ts` rewrites, keeping session cookies first-party (`SameSite=Lax`).
- [ ] Never place `DATABASE_URL`, `SECRET_KEY`, `RUNNER_INTERNAL_TOKEN`, or Neon credentials in Vercel.

## 3. Backend API (Render) + Neon PostgreSQL (Production)
- [ ] Deploy `sql-mastery-api` from [render.yaml](../render.yaml) (no Render PostgreSQL block; Neon is the production database).
- [ ] Set these environment variables in Render Dashboard:
  - `DATABASE_URL`: Neon **production** connection string (`?sslmode=require`)
  - `CORS_ORIGINS`: `https://sql-weld.vercel.app` (exact origin, no trailing slash)
  - `COOKIE_SECURE`: `true`
  - `COOKIE_SAMESITE`: `lax`
  - `ALLOW_REGISTRATION`: `false`
  - `SECRET_KEY`: generated random secret (`>= 32` characters)
  - `RUNNER_INTERNAL_TOKEN`: generated random secret
- [ ] Production startup **refuses to boot** if `SECRET_KEY`, `RUNNER_INTERNAL_TOKEN`, `DATABASE_URL`, or `COOKIE_SECURE` still have development defaults.
- [ ] Verify `/api/v1/health` returns `200` and `/api/v1/ready` returns `200 {"status":"ready","database":"connected"}`.
- [ ] Run `alembic upgrade head` against Neon's **direct (non-pooled)** URL.
- [ ] Create your owner account using `python scripts/create_owner.py`.

## 4. Security & Future Milestones
- [ ] Login rate limiting enforces short lockouts by both IP and email (`429` + `Retry-After`).
- [ ] Before Milestone 2 (MySQL 8.4 Playground), enforce limits via restricted MySQL account privileges rather than relying on SQL pattern filtering alone.
