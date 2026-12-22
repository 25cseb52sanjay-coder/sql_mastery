# SQL MASTERY — Approved Phase 1 Plan Summary

Date: 2026-12-22

## Core Architecture Decisions
1. **Frontend:** Next.js + React + TypeScript + Tailwind CSS + Lucide + Monaco (with lightweight mobile fallback), deployed on Vercel.
2. **Backend API:** FastAPI + SQLAlchemy 2 + Pydantic v2 + Alembic on a Linux VM (Render cannot run Docker-in-Docker).
3. **Application DB:** PostgreSQL, completely separate from learner MySQL sandboxes. (In production, prefer managed Postgres or a separate VM from the sandbox host.)
4. **Sandbox Runner:** Dedicated internal service spawning disposable **MySQL 8.4** containers with gVisor runtime (benchmarked in Phase 5), non-root user, dropped capabilities, read-only rootfs with size-bounded tmpfs, internal-only network, disabled `local_infile` and `FILE` privilege, `secure_file_priv=NULL`, and hard query/container timeouts.
5. **Authentication:** Pulled into Phase 2 (email/password + Google OAuth, ownership checks on every sandbox endpoint).
6. **Security Controls:** Built and tested in Phase 5 alongside the sandbox runner; Phase 9 is final audit and load test.
7. **First Public Release:** Levels 1–4 (Chapters 1–29, ~400 questions, 2 datasets). Unfinished chapters stay hidden.

## Color Tokens (`tokens.css`)

| Token | Light | Dark |
| --- | --- | --- |
| background | `#FFFFFF` | `#111318` |
| surface | `#F3F4F6` | `#1A2030` |
| text | `#14213D` | `#F8FAFC` |
| muted text | `#566174` | `#A3ADBF` |
| primary | `#2F55D4` | `#7C9BFF` |
| gold accent | `#8A6500` | `#E0B84C` |
| border | `#CBD2DC` | `#39445A` |

## Milestones
- **Phase 0:** Pre-flight (local tools, `PROJECT_SPEC.md` check)
- **Phase 1:** Architecture & Plan approval
- **Phase 2:** Skeleton, theme tokens, auth, Postgres migrations
- **Phase 3:** App shell, dashboard, navigation, syllabus (honest empty states)
- **Phase 4:** Lesson & content engine (Git -> Postgres validator/importer)
- **Phase 5:** MySQL 8.4 sandbox runner, gVisor benchmark, `DELIMITER` splitter, security tests
- **Phase 6:** Question bank & deterministic grading engine
- **Phase 7:** Datasets & guided projects (Levels 1–4 release content)
- **Phase 8:** Learning analytics, streaks, badges
- **Phase 9:** Final security review, load testing, backup/restore drill, launch
