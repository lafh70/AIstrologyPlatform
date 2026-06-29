# Audit Report — AI Astrology Intelligence Platform

## Información

- Proyecto: AI Astrology Intelligence Platform
- Auditor: AI Development Framework (aplicado con Claude Code)
- Fecha: 2026-06-29
- Alcance: Repositorio completo — backend, frontend, infraestructura, documentación
- Version del reporte: 1.0

---

## Executive summary

El proyecto tiene una base técnica sólida (modelos de BD, endpoints de charts/users, ephemeris, Docker) pero está en un estado que la documentación interna describe incorrectamente como "MVP COMPLETADO - Listo para Deploy". En realidad, 6 de los archivos de backend más importantes (AI, PDF, sessions, payments) existen únicamente como fragmentos de código en archivos Markdown y nunca fueron creados como archivos Python reales. Además hay una API key de OpenAI expuesta en texto plano y la verificación de JWT no es segura. El proyecto no está listo para producción. Puede llegar a estarlo en 2-4 días de trabajo enfocado.

---

## Alcance de auditoría

### Incluido

- Código backend (FastAPI, SQLAlchemy, Pydantic)
- Código frontend (Next.js, TypeScript)
- Configuración Docker Compose
- Documentación del proyecto
- Seguridad básica (secretos, auth, inputs)

### No incluido

- Tests de carga
- Revisión de migraciones Alembic (no ejecutadas)
- Análisis de dependencias por vulnerabilidades (pip audit / npm audit)
- Revisión de configuración de Clerk/Stripe dashboards

---

## Evidencia revisada

- Repositorio: C:\Users\Luis Alfonso\Desktop\AIstrologyPlatform
- Documentación: README.md, PROJECT_STATUS.md, NEXT_STEPS.md, docs/
- Pipelines: docker-compose.yml, Dockerfiles (sin CI/CD automatizado)
- Incidentes: ninguno documentado
- Archivos clave leídos: main.py, models.py, schemas.py, config.py, dependencies.py, api_v1_charts.py, api_v1_users.py, services_ephemeris.py, frontend/app/page.tsx, frontend/app/dashboard/page.tsx, STEP_5_6_7_COMPLETE.md

---

## Hallazgos priorizados

| ID | Severidad | Area | Hallazgo | Impacto | Recomendacion |
| --- | --- | --- | --- | --- | --- |
| A-001 | critical | security | API key de OpenAI expuesta en OPENAI_API_KEY.txt en texto plano | Key robada = billing ilimitado sobre la cuenta del owner | Revocar key AHORA en platform.openai.com. Archivo eliminado. Agregar *KEY*.txt a .gitignore — COMPLETADO |
| A-002 | high | security | JWT Clerk no verifica firma RS256 — usa jwt.get_unverified_claims() | Cualquier token falsificado con un sub válido puede acceder como ese usuario | Implementar JWKS verification con la URL de Clerk antes de producción |
| A-003 | high | backend | 6 archivos de backend no existen como archivos Python reales | Las features de IA, PDF, sesiones y pagos no están disponibles ni registradas en main.py | Crear services_ai.py, services_pdf.py, api_v1_interpretations.py, api_v1_reports.py, api_v1_sessions.py, api_v1_payments.py |
| A-004 | high | frontend | Frontend usa stub de Clerk (getToken devuelve null) | Ningún usuario puede autenticarse en producción | Reemplazar stub con @clerk/nextjs useAuth real |
| A-005 | high | backend | openai.ChatCompletion.create deprecated desde OpenAI SDK v1.0 | El servicio de IA falla en runtime con AttributeError | Usar openai.chat.completions.create |
| A-006 | high | backend | Stripe checkout con URLs hardcodeadas (example.com) | Los pagos redirigen a un sitio incorrecto después del checkout | Leer FRONTEND_URL desde settings |
| A-007 | high | documentation | PROJECT_STATUS.md declara "MVP COMPLETADO" cuando no lo está | Genera expectativas falsas y oculta trabajo pendiente real | Actualizar PROJECT_STATUS.md con estado real |
| A-008 | medium | backend | Rate limiting es un placeholder (pass) — sin control de costos de IA | Un usuario puede generar miles de interpretaciones y agotar el budget de OpenAI | Implementar rate limiting con Redis por tier antes de abrir al público |
| A-009 | medium | backend | Sin tests automatizados de ningún tipo | Regresiones no detectadas en deploy | Crear tests mínimos: health, auth, create chart, get chart |
| A-010 | medium | devops | Sin CI/CD pipeline | El deploy es manual sin validación automática | Configurar GitHub Actions básico |
| A-011 | medium | backend | Modelos de Anthropic sin versión fija (claude-3-opus sin fecha) | El modelo puede cambiar o deprecarse sin aviso | Usar modelo con versión: claude-sonnet-4-6 o claude-opus-4-8 |
| A-012 | low | backend | share_url hardcodeada como example.com | Link de compartir carta no funciona | Leer desde FRONTEND_URL en config |
| A-013 | low | frontend | Páginas /sign-in y /sign-up referenciadas pero no implementadas | Error 404 en flujo de autenticación | Implementar pages de Clerk o usar componentes built-in de @clerk/nextjs |

---

## Evaluación por área

| Area | Estado | Comentario |
| --- | --- | --- |
| Producto | good | Idea clara, usuarios definidos, tiers de suscripción bien pensados, flujo lógico |
| Arquitectura | good | Monolito modular con FastAPI + Next.js es apropiado para el tamaño. Modelos de BD bien diseñados con soft deletes e índices |
| Código backend implementado | good | api_v1_charts.py, api_v1_users.py, dependencies.py, config.py son sólidos y están bien estructurados |
| Código backend faltante | critical | 6 archivos que el status doc marca como completos no existen como archivos Python |
| Frontend | warning | Estructura correcta pero Clerk stub impide cualquier autenticación real |
| Testing | poor | Sin ningún test automatizado |
| Seguridad | warning | API key expuesta (crítico, parcialmente corregido), JWT sin verificar firma |
| DevOps | warning | Docker Compose bien configurado para desarrollo. Sin CI/CD. Deploy manual documentado pero no ejecutado |
| Documentación | warning | Documentación abundante pero PROJECT_STATUS.md inexacto respecto al estado real del código |

---

## Quick wins

1. Revocar y rotar la API key de OpenAI en platform.openai.com (5 min — URGENTE).
2. Crear los 6 archivos de backend faltantes desde el código documentado en STEP_5_6_7_COMPLETE.md, corrigiendo los bugs conocidos.
3. Registrar los 4 routers nuevos en main.py.
4. Reemplazar stub de Clerk en el frontend con @clerk/nextjs useAuth.
5. Actualizar PROJECT_STATUS.md con el estado real.

---

## Plan 30/60/90

### 30 días — Llegar a producción real

- [ ] Revocar y rotar API key de OpenAI.
- [ ] Implementar los 6 archivos de backend faltantes (con bugs corregidos).
- [ ] Registrar los 4 nuevos routers en main.py.
- [ ] Implementar verificación JWT RS256 con JWKS de Clerk.
- [ ] Activar @clerk/nextjs real en frontend.
- [ ] Crear páginas /sign-in y /sign-up con componentes Clerk.
- [ ] Configurar variables de entorno reales (Clerk, Stripe, Supabase, OpenAI, Anthropic).
- [ ] Deploy a Railway (backend) + Vercel (frontend).
- [ ] Ejecutar migraciones Alembic en producción.
- [ ] Tests mínimos: health, auth, create/get chart, interpret.

### 60 días — Calidad y primeros usuarios

- [ ] Implementar rate limiting con Redis por tier de suscripción.
- [ ] Configurar Stripe productos y precios reales (no test mode).
- [ ] Implementar webhook de Stripe para actualizar subscription_tier en BD.
- [ ] Configurar Sentry para error tracking.
- [ ] Implementar Google Analytics o Plausible.
- [ ] Agregar privacy policy con datos que se almacenan (birth data).
- [ ] 50+ early adopters con feedback documentado.

### 90 días — Estabilidad y crecimiento

- [ ] CI/CD con GitHub Actions (lint + test + deploy automático).
- [ ] Rate limiting y monitoreo de costos de IA.
- [ ] Tests de integración para flujos críticos.
- [ ] Visualización básica de cartas (D3.js o SVG).
- [ ] Iteración basada en feedback de usuarios reales.
- [ ] Evaluar cartas de tránsitos y retornos solares según demanda.

---

## Riesgos aceptados

| Riesgo | Motivo | Owner | Fecha de revision |
| --- | --- | --- | --- |
| Sin visualización gráfica de cartas en MVP | Scope control — los datos están en la BD y en JSON, la UI puede agregarse después | Luis | 2026-07-29 |
| Un solo tier de plan gratuito sin límite de cartas en MVP | Permite tracción inicial; rate limiting se agrega en 60 días | Luis | 2026-07-29 |

---

## Preguntas abiertas

- ¿Cuál es el modelo de negocio principal — B2C (usuarios finales) o B2B (astrólogos profesionales)?
- ¿El bucket de Supabase para PDFs debe ser privado con URLs firmadas o público?
- ¿Se necesita soporte en español para las interpretaciones de IA (el prompt actual está en español pero el UI en inglés)?
- ¿Hay un dominio comprado ya para el deploy?
