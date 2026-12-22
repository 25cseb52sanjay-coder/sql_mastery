# SQL MASTERY

Interactive SQL learning platform built around **MySQL 8.4** practice sandboxes and a **PostgreSQL** application database.

## Status

**Phase 2 skeleton initialized** (no fake metrics or placeholder data).

- ✅ Monorepo structure (`apps/web`, `apps/api`, `apps/runner`, `content`, `tools`, `infra`, `docs`)
- ✅ Approved Phase 1 plan documented in [docs/PHASE1_PLAN.md](docs/PHASE1_PLAN.md)
- ✅ Theme tokens (`apps/web/src/styles/tokens.css`) matching light/dark palettes
- ✅ FastAPI starter API (`apps/api`) with `/api/v1/health` and auth/config scaffolding
- ✅ Sandbox runner MySQL 8.4 hardened config (`apps/runner/mysql/my.cnf`) and tested `DELIMITER`-aware SQL statement splitter
- ✅ Content validator (`tools/validate_content.py`)
- ⏳ Node.js LTS, Docker/WSL2, and PostgreSQL must be installed locally (or provisioned on a remote dev VM) to run the full stack.

## Directory Layout

```text
.
├── apps/
│   ├── web/            Next.js + React + TypeScript + Tailwind + Monaco
│   ├── api/            FastAPI + SQLAlchemy 2 + Pydantic v2 + Alembic
│   └── runner/         Isolated MySQL 8.4 sandbox runner & SQL splitter
├── content/            Curriculum (Git-managed Markdown, JSON, SQL)
├── tools/              Content validator and importer scripts
├── infra/              Docker Compose and deployment configs
└── docs/               Architecture specs and Phase 1 plan
```

## Quick Start (Once Prerequisites Are Installed)

### Prerequisites
- **Python 3.12+** (tested on `3.13.4`)
- **Node.js 22 LTS** + npm (for `apps/web`)
- **Docker** + Compose (for PostgreSQL and MySQL 8.4 sandboxes)

### 1. Environment Variables
```powershell
Copy-Item .env.example .env
```

### 2. Run API Unit Checks / SQL Splitter Tests (works right now with Python)
```powershell
python -m unittest discover -s apps/runner/tests -v
python tools/validate_content.py content
```

### 3. Start Services (after installing Docker & Node.js)
```powershell
docker compose -f infra/docker-compose.yml up -d postgres
cd apps/api; pip install -e ".[dev]"; uvicorn app.main:app --reload
cd apps/web; npm install; npm run dev
```

## Release Strategy
- First public release targets **Levels 1–4** (Chapters 1–29, ~400 questions, 2 datasets).
- Unfinished chapters stay hidden rather than displaying placeholder text.
- `content/solutions/` is never shipped to the browser.
