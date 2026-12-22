# SQL MASTERY — Deployment & Launch Checklist

## 1. Frontend (Vercel)
- [ ] Import `https://github.com/25cseb52sanjay-coder/sql_mastery.git` into Vercel.
- [ ] Set **Root Directory** to `apps/web`.
- [ ] Set `NEXT_PUBLIC_API_URL=https://<render-api-domain>/api/v1`.
- [ ] Verify `/`, `/syllabus`, `/lessons`, and `/lessons/introduction-to-databases` render cleanly in both light and dark themes.

## 2. Backend API & PostgreSQL (Render)
- [ ] Create Blueprint from [render.yaml](../render.yaml).
- [ ] Confirm `sql-mastery-api` health check `/api/v1/health` returns `200`.
- [ ] Set `CORS_ORIGINS` to your exact Vercel production URL.
- [ ] Set `COOKIE_SECURE=true` (and `COOKIE_DOMAIN` if using a shared parent domain such as `api.<domain>` + `app.<domain>`).
- [ ] Run `alembic upgrade head` against Render PostgreSQL before opening registrations.
- [ ] Confirm `SECRET_KEY` and `RUNNER_INTERNAL_TOKEN` are generated random secrets.

## 3. Sandbox Runner (Isolated Linux VM — Required for Live MySQL 8.4)
Render does not support Docker-in-Docker, so deploy `apps/runner` on a separate Linux VM with **no app database credentials or user secrets**:
- [ ] Install Docker Engine + gVisor (`runsc`).
- [ ] Build `sqlmastery-mysql:8.4` from `apps/runner/mysql/Dockerfile`.
- [ ] Benchmark MySQL 8.4 memory/startup under gVisor and tune `SANDBOX_MEMORY_LIMIT` and `MAX_ACTIVE_SANDBOXES`.
- [ ] Restrict port access so only the FastAPI backend can reach `/internal/*` with `X-Runner-Token`.
- [ ] Configure automated orphan container reaping on runner restart.

## 4. Pre-Launch Security & Reliability Audit
- [ ] Run security test suite against live sandbox container:
  - `LOAD_FILE`, `INTO OUTFILE`, `LOAD DATA LOCAL INFILE` blocked by both policy and MySQL privileges.
  - Infinite recursion / runaway queries terminated by timeout + container kill.
  - Cross-user sandbox requests rejected with `403`.
  - No outbound network access from learner containers.
- [ ] Run concurrent load test at expected peak users (start with 10).
- [ ] Perform a PostgreSQL backup and restore drill into a fresh database.
- [ ] Verify keyboard navigation and WCAG 2.2 AA contrast in light and dark themes.
- [ ] Add email verification and password reset before public open registration.
