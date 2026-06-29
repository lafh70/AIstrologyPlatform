# AI Astrology Platform — Project Status

**Fecha:** 2026-06-29
**Auditado con:** AI Development Framework v1.0
**Estado real:** Backend base completo. Features de IA/PDF/pagos implementadas. Listo para configurar .env y hacer deploy.

---

## IMPLEMENTADO Y VERIFICADO

### Backend (FastAPI)
- [x] Configuración base (config.py con Pydantic Settings v2)
- [x] SQLAlchemy models (7 tablas: users, natal_charts, interpretations, pdf_reports, sessions, payments, audit_logs)
- [x] Pydantic schemas completos (validación de todos los endpoints)
- [x] Autenticación Clerk JWT (dependencia get_current_user)
- [x] CRUD endpoints — Users (/api/v1/users)
- [x] CRUD endpoints — Charts (/api/v1/charts) con Swiss Ephemeris real
- [x] Swiss Ephemeris integration (services_ephemeris.py)
- [x] AI service — OpenAI + Anthropic (services_ai.py) — SDK v1.x correcto
- [x] PDF generation — ReportLab + Supabase upload (services_pdf.py)
- [x] Interpretation endpoints (/api/v1/charts/{id}/interpret)
- [x] PDF export endpoints (/api/v1/charts/{id}/export-pdf)
- [x] Sessions CRM endpoints (/api/v1/sessions)
- [x] Payments + Stripe webhook (/api/v1/payments)
- [x] Error handling & logging
- [x] Todos los routers registrados en main.py

### Frontend (Next.js 14)
- [x] Estructura base Next.js App Router
- [x] TypeScript + Tailwind configurado
- [x] Landing page
- [x] Dashboard (lista de cartas)
- [x] Páginas: new chart, chart detail
- [ ] Clerk SDK real (actualmente stub — requiere NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY)
- [ ] Páginas /sign-in y /sign-up (solo linked, no implementadas)

### Database (PostgreSQL)
- [x] Schema SQL completo (docs/DATABASE_SCHEMA.sql)
- [x] Alembic configurado
- [ ] Migraciones ejecutadas (pendiente en deploy)

### Infrastructure
- [x] Docker Compose (dev environment)
- [x] Dockerfiles (backend/frontend)
- [x] .env.example configurado
- [x] requirements.txt actualizado

### Documentación (Framework aplicado)
- [x] docs/ONE_PAGE_BRIEF.md
- [x] docs/AUDIT_REPORT.md
- [x] docs/RISK_REGISTER.md

---

## PENDIENTE ANTES DE PRODUCCIÓN

### Crítico
- [ ] **REVOCAR API KEY DE OPENAI** — key fue expuesta en OPENAI_API_KEY.txt (archivo eliminado)
- [ ] Configurar .env con todas las keys reales
- [ ] Implementar verificación JWT RS256 con JWKS de Clerk (dependencies.py:93 — TODO existente)
- [ ] Activar @clerk/nextjs real en frontend (reemplazar stub en dashboard/page.tsx)
- [ ] Implementar páginas /sign-in y /sign-up

### Deploy
- [ ] Deploy backend a Railway
- [ ] Deploy frontend a Vercel
- [ ] Dominio + DNS
- [ ] Ejecutar migraciones Alembic en producción (`railway run alembic upgrade head`)
- [ ] Configurar variables de entorno en Railway y Vercel

### Calidad
- [ ] Tests mínimos (health, auth, create chart, interpret)
- [ ] Rate limiting con Redis (check_rate_limit es placeholder)
- [ ] Monitoreo de costos de IA por usuario/tier

---

## Variables de entorno requeridas

```bash
# Backend (.env)
ENVIRONMENT=production
DATABASE_URL=postgresql://user:pass@host/db
REDIS_URL=redis://host:6379
CLERK_SECRET_KEY=sk_live_xxx
CLERK_PUBLISHABLE_KEY=pk_live_xxx
OPENAI_API_KEY=sk-xxx          # NUEVA KEY — la anterior fue comprometida
ANTHROPIC_API_KEY=sk-ant-xxx
STRIPE_SECRET_KEY=sk_live_xxx
STRIPE_WEBHOOK_SECRET=whsec_xxx
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_KEY=eyJxxx
SUPABASE_BUCKET_NAME=astrology-pdfs
SECRET_KEY=your-random-secret
FRONTEND_URL=https://tu-dominio.com

# Frontend (.env.local)
NEXT_PUBLIC_API_URL=https://tu-backend.railway.app/api/v1
NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=pk_live_xxx
```

---

## Stack

```
Frontend:    Next.js 14, TypeScript, Tailwind, Clerk
Backend:     FastAPI, SQLAlchemy, Pydantic v2
Database:    PostgreSQL, Alembic
Ephemeris:   Swiss Ephemeris (pyswisseph)
AI:          OpenAI SDK v1.x (gpt-4o), Anthropic SDK (claude-sonnet-4-6)
PDF:         ReportLab + Supabase Storage
Payments:    Stripe
Auth:        Clerk
Deploy:      Railway (backend) + Vercel (frontend)
```
