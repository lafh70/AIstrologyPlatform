# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

# AIstrologist — AI-Powered Astrological Platform

Full-stack SaaS: birth chart calculation → AI interpretations → PDF reports → payment processing.

**OS & Shell**: Windows 11 Pro, PowerShell 7. Use PowerShell syntax exclusively; no Bash-only features.

## Tech Stack

| Layer | Technology |
|---|---|
| **Backend** | FastAPI 0.104, SQLAlchemy 2.0, Alembic, PostgreSQL, Redis, Celery |
| **Frontend** | Next.js 14 (App Router), TypeScript, Tailwind, React Hook Form, Zustand |
| **Auth** | Clerk (JWT RS256, claim `sub` = user ID) |
| **AI** | OpenAI 1.47.0 or Anthropic 0.45.1 (user-configurable per request) |
| **Ephemeris** | pyswisseph 2.10 (Swiss Ephemeris) — real astronomical calculations |
| **Reports** | ReportLab 4.0 (PDF generation) + SVG rendering |

## Quick Start

```powershell
# Setup: one-step (includes Docker postgres/redis)
.\install-and-run.ps1

# Or manual: activate venv, then run services
& .\venv\Scripts\Activate.ps1
cd backend && uvicorn main:app --reload --port 8000  # Terminal 1
cd frontend && npm run dev                            # Terminal 2
```

**Keys:** `.env` in repo root; API at `http://localhost:8000`; Swagger at `/docs`

## Development Commands

### Backend (Python)

```powershell
# Enter backend venv
& .\venv\Scripts\Activate.ps1
cd backend

# Run development server (auto-reload)
uvicorn main:app --reload --port 8000

# Linting (ruff)
ruff check .                    # Find issues
ruff check --fix .              # Auto-fix formatting

# Type checking (mypy)
mypy . --ignore-missing-imports

# Run tests
pytest                          # All tests
pytest test_workflow.py         # Single file
pytest -v                       # Verbose output
pytest -k "test_name"           # Specific test

# Database migrations
alembic revision --autogenerate -m "description"  # Create migration
alembic upgrade head                              # Apply migrations
alembic downgrade base                            # Reset DB (⚠️ destructive)
alembic current                                   # Check current revision
```

### Frontend (TypeScript/Next.js)

```powershell
cd frontend

# Development server (auto-reload)
npm run dev

# Type checking
npm run type-check              # or: tsc --noEmit

# Linting
npm run lint                    # ESLint with Next.js config

# Production build
npm run build && npm start

# Clean reinstall
rm -r node_modules && npm install
```

## Architecture

**Backend Data Model** (`backend/models.py`):
- `User` — Base entity; auto-created on first Clerk JWT login (claim `sub`)
- `Chart` — Birth chart data with `ephemeris_data` (nested JSON from pyswisseph)
- `Interpretation` — AI-generated reading (OpenAI or Anthropic)
- `Report` — PDF document (generated via ReportLab)
- `Session` — Consultation booking/tracking
- `Payment` — Stripe integration for paid features

**Request Flow**:
1. Frontend submits birth data (Clerk JWT in `Authorization` header)
2. `dependencies.py:get_current_user()` extracts JWT claim `sub`, auto-creates User if needed
3. API endpoint (e.g., `api_v1_charts.create_chart()`) validates via Pydantic schema
4. Service layer (`services_*.py`) handles business logic:
   - `services_ephemeris.py` — Calculate planetary positions via pyswisseph
   - `services_ai.py` — Generate interpretations (Claude/GPT-4)
   - `services_pdf.py` — Render PDF reports
   - `services_svg_renderer.py` — SVG chart visualization
   - `services_arabic_parts.py` — Specialized Arabic Parts calculation
5. Database transaction via SQLAlchemy ORM
6. Response serialized via Pydantic `.model_dump()`

**Directory Structure**:
- `backend/main.py` — FastAPI app + router registration
- `backend/models.py` — SQLAlchemy ORM classes
- `backend/schemas.py` — Pydantic v2 request/response schemas
- `backend/dependencies.py` — Auth, DB session injection, pagination
- `backend/config.py` — Settings from `.env`
- `backend/api_v1_*.py` — REST endpoints (users, charts, interpretations, etc.)
- `backend/services_*.py` — Business logic (ephemeris, AI, PDF, SVG, Arabic Parts)
- `backend/alembic/versions/` — Migration scripts

- `frontend/app/` — Next.js App Router pages + Clerk wrapper
- `frontend/app/page.tsx` — Home page
- `frontend/app/dashboard/page.tsx` — User dashboard
- `frontend/app/charts/page.tsx` — Charts listing
- `frontend/app/chart/[id]/page.tsx` — Chart detail + interpretation display
- `frontend/lib/api.ts` — Axios client with JWT injection via `setAuthToken()`
- `frontend/components/` — Reusable React components

## Authentication

Clerk issues RS256 JWT tokens; the `sub` claim contains the user ID.

**Flow**:
1. **Frontend**: On login, Clerk returns JWT token
2. **Frontend → Backend**: Call `lib/api.setAuthToken(token)` to inject `Authorization: Bearer <jwt>` into all HTTP requests
3. **Backend**: `dependencies.py:get_current_user()` verifies RS256 signature (no shared secret), extracts `claims["sub"]`, auto-creates `User` row if first login
4. **Dev mode**: Set `ENVIRONMENT=development` to skip JWT validation for test token `"dev-token"`

**Critical**: Never use HS256 or a shared SECRET_KEY to verify Clerk JWTs — always use RS256 public key.

## Database Migrations (Alembic)

Always use autogenerate for schema changes:

```powershell
cd backend

# 1. Modify models.py
# 2. Generate migration
alembic revision --autogenerate -m "add user_timezone_field"

# 3. Review the generated file: alembic/versions/xxxx_add_user_timezone_field.py
# 4. Apply it
alembic upgrade head

# 5. Frontend/service code uses the new column
```

Common issues:
- `psycopg2` errors on first run → ensure PostgreSQL is running (Docker: `docker-compose up -d`)
- Migration doesn't detect your change → verify `models.py` import in `alembic/env.py`
- Rollback: `alembic downgrade <revision_hash>` (use `alembic history` to find it)

## Known Risks & Open Issues

⚠️ **Schema Mismatch**: Frontend sends `birth_city/birth_lat/birth_lon`; backend schema is `birth_location/latitude/longitude`. Frontend → backend mapping is incomplete.

⚠️ **Chart Data Structure Inconsistency**: Chart creation populates `ephemeris_data` (nested JSON), but some code assumes flat fields (`planet_data`, `houses`, `aspects`). Serialization may fail in interpretations or PDF rendering.

⚠️ **Windows + pyswisseph**: Python 3.12+ may fail to build pyswisseph; use **Python 3.11** on Windows. Docker avoids this issue.

⚠️ **Missing Clerk Config**: Clerk public key is not validated in dev mode; in production, verify `settings.CLERK_PUBLIC_KEY` is set.

## Custom Agents

Use these domain-specific agents for faster, more accurate solutions:

- `@backend` — FastAPI, SQLAlchemy 2.0, Alembic, database schema, auth, Clerk JWT, Stripe
- `@frontend` — Next.js 14 App Router, TypeScript, Tailwind, Zustand, Clerk integration
- `@astro-ai` — Swiss Ephemeris calculations, birth chart interpretation, astrological logic, Arabic Parts

Example: `@backend migrate users table to add timezone field` or `@astro-ai compute planetary aspects for a given birth time`.

## Pydantic v2 Notes

- Use `.model_dump()` (not `.dict()`) for serialization
- Use `model_config = ConfigDict(...)` in schemas (not `class Config`)
- Validation errors returned in `errors` list; iterate over it, don't just print the exception

## Key File Patterns

- **Models** → `backend/models.py` (SQLAlchemy ORM, define relationships carefully)
- **Request/Response** → `backend/schemas.py` (Pydantic v2, `.model_dump()`)
- **Endpoints** → `backend/api_v1_*.py` (FastAPI router, single domain per file)
- **Business Logic** → `backend/services_*.py` (stateless functions, no ORM queries directly)
- **Config** → `backend/config.py` (Settings from `.env`, use `pydantic_settings`)
- **Dependencies** → `backend/dependencies.py` (DB session, auth, pagination)

## Environment Variables

See `.env.example` for the full template. Key variables:

```powershell
# Database
DATABASE_URL=postgresql://aistrologist:password@localhost:5432/aistrologist_db
REDIS_URL=redis://localhost:6379

# API keys
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-...
STRIPE_API_KEY=sk_...

# Auth
CLERK_PUBLIC_KEY=pk_...
CLERK_API_KEY=sk_...

# App
ENVIRONMENT=development  # or "production"
DEBUG=True               # False in production
ALLOWED_ORIGINS=["http://localhost:3000"]
```

## Testing Strategy

**Backend**:
- Unit tests in `backend/test_*.py` (pytest)
- Focus on services (ephemeris, AI, PDF) and critical endpoints
- Use fixtures for DB (in-memory SQLite for speed) and mocked AI responses

**Frontend**:
- ESLint for syntax/import errors (`npm run lint`)
- TypeScript for type safety (`npm run type-check`)
- No Jest tests configured yet; add if needed

Run tests:
```powershell
cd backend && pytest -v
```

## Troubleshooting

**Backend won't start**:
- Check `.env` exists and `DATABASE_URL` points to running PostgreSQL
- Verify `ENVIRONMENT=development` to skip Clerk JWT validation in dev

**Database errors (psycopg2)**:
- Ensure PostgreSQL is running: `docker-compose up -d postgres`
- Check `DATABASE_URL` matches your postgres container/local install
- Reset migrations: `alembic downgrade base && alembic upgrade head` (⚠️ deletes data)

**Frontend can't reach backend**:
- Verify `.env` has `NEXT_PUBLIC_API_URL=http://localhost:8000`
- Check CORS settings in `backend/config.py`: `ALLOWED_ORIGINS` must include frontend URL

**pyswisseph build fails on Windows**:
- Use Python 3.11 (not 3.12+)
- Or use Docker: `docker-compose build && docker-compose up`

**Clerk JWT not validated**:
- Set `ENVIRONMENT=development` to skip validation and use `"dev-token"`
- In production, verify `.env` has valid `CLERK_PUBLIC_KEY`

## References

- **ADRs** (`docs/adr/`): ADR-007 (AI providers), ADR-011 (ephemeris), ADR-009 (code quality)
- **Setup**: `SETUP_INSTRUCTIONS.md`
- **Features**: `README.md`
- **API Docs**: FastAPI Swagger at `/docs` (running backend) or ReDoc at `/redoc`
