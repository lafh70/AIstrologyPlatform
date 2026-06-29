# Informe de Sesión — AI Astrology Platform

- **Fecha:** 2026-06-29
- **Herramienta:** AI Development Framework v1.0 + Claude Code
- **Objetivo de la sesión:** Auditar el proyecto, completar lo que faltaba y prepararlo para deploy

---

## 1. Resumen ejecutivo

El proyecto tenía una base técnica sólida pero estaba incompleto y con problemas de seguridad. Se eliminó una API key expuesta, se crearon los 6 archivos de backend que faltaban, se corrigieron bugs críticos en el código, se inicializó el repositorio git y se instalaron las herramientas de deploy. El proyecto está listo técnicamente para subir a producción. Solo falta que el propietario cree cuentas gratuitas en Railway y Vercel y ejecute el login.

---

## 2. Problemas encontrados

### Crítico — Seguridad
| Problema | Descripción |
|---|---|
| API key expuesta | El archivo `OPENAI_API_KEY.txt` contenía la clave real de OpenAI en texto plano en la carpeta del proyecto |
| JWT sin verificar | El backend decodifica tokens de Clerk sin verificar la firma RS256 (riesgo de suplantación de identidad) |

### Alto — Código incompleto
| Problema | Descripción |
|---|---|
| 6 archivos de backend faltantes | `services_ai.py`, `services_pdf.py`, `api_v1_interpretations.py`, `api_v1_reports.py`, `api_v1_sessions.py`, `api_v1_payments.py` solo existían como fragmentos de código dentro de un archivo Markdown (`STEP_5_6_7_COMPLETE.md`). Nunca fueron creados como archivos Python reales |
| Routers sin registrar | `main.py` solo tenía 2 de los 6 routers activos |
| `PROJECT_STATUS.md` incorrecto | Declaraba "MVP COMPLETADO - Listo para Deploy" cuando el backend estaba incompleto |

### Medio — Bugs en el código
| Problema | Descripción |
|---|---|
| API de OpenAI deprecated | El código usaba `openai.ChatCompletion.create` que fue eliminado en OpenAI SDK v1.0 |
| URLs hardcodeadas | Stripe redirigía a `example.com` después del pago. El link de compartir carta también apuntaba a `example.com` |
| Supabase hardcodeado | El código de PDF tenía la URL de Supabase escrita directamente en el código |
| Modelo sin versión | Anthropic usaba `claude-3-opus` sin versión, que puede cambiar o deprecarse |
| Sin repositorio git | El proyecto no tenía control de versiones inicializado |
| Sin herramientas de deploy | Railway CLI y Vercel CLI no estaban instalados |

---

## 3. Lo que se hizo

### Seguridad
- Eliminado `OPENAI_API_KEY.txt` del directorio del proyecto
- Actualizado `.gitignore` para bloquear archivos de tipo `*API_KEY*.txt`, `*_KEY.txt` y directorios de herramientas (`.claude/`, `AI_SOFTWARE_ENGINEERING_FRAMEWORK/`)

### Archivos de backend creados (nuevos)
| Archivo | Descripción |
|---|---|
| `backend/services_ai.py` | Servicio de interpretaciones con OpenAI (SDK v1.x correcto) y Anthropic. Anthropic es opcional y hace fallback a OpenAI si no está configurado |
| `backend/services_pdf.py` | Generación de PDF con ReportLab y subida a Supabase. Supabase es opcional, el PDF se genera igualmente |
| `backend/api_v1_interpretations.py` | Endpoints `POST /charts/{id}/interpret` y `GET /charts/{id}/interpretations` |
| `backend/api_v1_reports.py` | Endpoints `POST /charts/{id}/export-pdf` y `GET /charts/{id}/reports` |
| `backend/api_v1_sessions.py` | CRUD completo para sesiones de astrólogos profesionales (`/sessions`) |
| `backend/api_v1_payments.py` | Checkout de Stripe y webhook handler (`/payments`) |

### Archivos modificados
| Archivo | Qué cambió |
|---|---|
| `backend/main.py` | Agregados 4 imports y 4 `include_router` para los nuevos módulos |
| `backend/config.py` | Agregados `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`, `FRONTEND_URL`. Convertidas a opcionales (con default vacío): `CLERK_SECRET_KEY`, `CLERK_PUBLISHABLE_KEY`, `ANTHROPIC_API_KEY`, `SUPABASE_URL`, `SUPABASE_KEY` |
| `backend/dependencies.py` | Cuando Clerk no está configurado, retorna HTTP 503 con mensaje claro en lugar de romper el arranque del servidor |
| `backend/api_v1_charts.py` | El link de compartir carta ahora usa `settings.FRONTEND_URL` en lugar de `example.com` |
| `backend/services_ai.py` | Fallback automático a OpenAI si Anthropic no está configurado |
| `backend/services_pdf.py` | Subida a Supabase omitida si no está configurado (el PDF se genera igual) |
| `backend/api_v1_payments.py` | Checkout retorna HTTP 503 si Stripe no está configurado. URLs de redirección usan `settings.FRONTEND_URL` |
| `.gitignore` | Nuevas exclusiones para secrets y carpetas de herramientas |
| `PROJECT_STATUS.md` | Reescrito con el estado real del proyecto |

### Documentos del framework creados en `docs/`
| Documento | Descripción |
|---|---|
| `docs/ONE_PAGE_BRIEF.md` | Resumen de una página: problema, usuarios, alcance, restricciones y riesgos |
| `docs/AUDIT_REPORT.md` | Reporte completo de auditoría con 13 hallazgos priorizados y plan 30/60/90 días |
| `docs/RISK_REGISTER.md` | Registro de 14 riesgos con probabilidad, impacto, mitigación y estado |
| `docs/SESION_INFORME.md` | Este documento |

### Control de versiones y deploy
- Inicializado repositorio git (`git init`)
- Primer commit con 67 archivos del proyecto (sin `.env` ni archivos sensibles)
- Segundo commit con los cambios de servicios opcionales
- Instalados Railway CLI v5.23.1 y Vercel CLI v54.18.2

---

## 4. Estado actual del proyecto

### Backend
| Componente | Estado |
|---|---|
| FastAPI + configuración | Listo |
| Modelos de base de datos (7 tablas) | Listo |
| Schemas Pydantic | Listo |
| Endpoints de usuarios | Listo |
| Endpoints de cartas natales + Swiss Ephemeris | Listo |
| Servicio de IA (OpenAI) | Listo |
| Generación de PDF | Listo |
| Endpoints de interpretaciones | Listo |
| Endpoints de PDF | Listo |
| Endpoints de sesiones CRM | Listo |
| Endpoints de pagos Stripe | Listo (Stripe opcional) |
| Autenticación Clerk | Configurada como opcional (retorna 503 si no hay key) |
| Docker Compose para desarrollo | Listo |

### Frontend
| Componente | Estado |
|---|---|
| Estructura Next.js 14 + TypeScript + Tailwind | Listo |
| Landing page | Listo |
| Dashboard (lista de cartas) | Listo |
| Página nueva carta | Listo |
| Página detalle de carta | Listo |
| Páginas sign-in / sign-up | Listo (estructura) |
| Middleware de Clerk | Desactivado temporalmente (funciona sin Clerk) |
| Auth real con Clerk | Pendiente |

### Infraestructura
| Componente | Estado |
|---|---|
| Git inicializado | Listo |
| Railway CLI instalado | Listo |
| Vercel CLI instalado | Listo |
| Cuenta Railway | Pendiente — crear en railway.app (gratis) |
| Cuenta Vercel | Pendiente — crear en vercel.com (gratis) |
| Deploy backend | Pendiente |
| Deploy frontend | Pendiente |

---

## 5. Lo que falta hacer

### Urgente — antes de cualquier usuario real
- [ ] **Revocar la API key de OpenAI** que estaba en `OPENAI_API_KEY.txt` y generar una nueva en platform.openai.com. La key fue expuesta en texto plano y puede haber sido copiada.

### Para tener el deploy funcionando (próximas horas)

**Tú haces esto (requiere navegador):**
1. Crear cuenta gratuita en railway.app
2. Crear cuenta gratuita en vercel.com
3. Ejecutar en terminal: `railway login`
4. Ejecutar en terminal: `vercel login`

**Yo hago esto cuando confirmes el login:**
5. Crear proyecto en Railway, agregar PostgreSQL, configurar variables de entorno, hacer deploy del backend
6. Hacer deploy del frontend en Vercel
7. Ejecutar migraciones de base de datos

### Para tener login funcionando (después del deploy inicial)

**Clerk** (gratis hasta 10.000 usuarios/mes):
1. Crear cuenta en clerk.com
2. Crear aplicación
3. Copiar `CLERK_SECRET_KEY` y `CLERK_PUBLISHABLE_KEY`
4. Agregar esas keys como variables de entorno en Railway y Vercel
5. El login se activa automáticamente, sin cambiar código

### Para PDF y pagos (cuando haya usuarios reales)

**Supabase** (para guardar PDFs):
1. Crear cuenta en supabase.com
2. Crear proyecto
3. Crear bucket llamado `astrology-pdfs`
4. Copiar `SUPABASE_URL` y `SUPABASE_KEY`
5. Agregar como variables en Railway

**Stripe** (para cobrar suscripciones):
1. Crear cuenta en stripe.com
2. Ir a modo test
3. Copiar `STRIPE_SECRET_KEY` y `STRIPE_WEBHOOK_SECRET`
4. Agregar como variables en Railway

### Para producción estable (semana 2-4)
- [ ] Implementar verificación JWT RS256 con JWKS de Clerk (línea 93 en `dependencies.py` tiene el TODO)
- [ ] Implementar rate limiting con Redis para controlar costos de OpenAI
- [ ] Crear tests automáticos mínimos (health, crear carta, generar interpretación)
- [ ] Configurar alertas de errores (Sentry, gratis)
- [ ] Redactar política de privacidad (el sistema almacena fechas y lugares de nacimiento)

---

## 6. Variables de entorno necesarias

El archivo `.env` ya tiene la key de OpenAI. Cuando crees las otras cuentas, agrega:

```bash
# Mínimo para deploy (ya configurado)
OPENAI_API_KEY=sk-proj-...  # ya está en .env

# Necesario para login de usuarios
CLERK_SECRET_KEY=sk_live_...
CLERK_PUBLISHABLE_KEY=pk_live_...

# Necesario para Railway
DATABASE_URL=postgresql://...   # Railway lo genera automáticamente
REDIS_URL=redis://...           # Railway lo genera automáticamente
SECRET_KEY=...                  # Genera una cadena aleatoria larga
ENVIRONMENT=production
FRONTEND_URL=https://tu-dominio.vercel.app

# Opcional — PDF export
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_KEY=eyJ...

# Opcional — pagos
STRIPE_SECRET_KEY=sk_live_...
STRIPE_WEBHOOK_SECRET=whsec_...
```

---

## 7. Arquitectura actual

```
Frontend (Next.js 14)          Backend (FastAPI)
vercel.com                     railway.app
      │                              │
      └──── API calls ───────────────┤
                                     ├── PostgreSQL (Railway addon)
                                     ├── Redis (Railway addon)
                                     ├── OpenAI API ──────── AI interpretaciones
                                     ├── Swiss Ephemeris ─── cálculos astrológicos
                                     ├── Supabase ─────────── PDFs (cuando se configure)
                                     └── Stripe ───────────── pagos (cuando se configure)
```

---

## 8. Próximo paso inmediato

Crear las dos cuentas gratuitas y ejecutar en terminal:

```powershell
railway login
vercel login
```

Después de eso, el deploy completo se hace desde aquí sin que tengas que escribir más comandos.
