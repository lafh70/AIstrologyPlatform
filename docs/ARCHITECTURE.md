# Arquitectura - AI Astrology Intelligence Platform

## Stack Tecnológico

```
┌─────────────────────────────────────────────────────────────┐
│                    FRONTEND (Next.js 14)                     │
│  ┌─────────────────────────────────────────────────────┐    │
│  │  React Components | Clerk Auth | shadcn/ui          │    │
│  │  Tailwind CSS | TypeScript | React Query            │    │
│  └─────────────────────────────────────────────────────┘    │
│              ↓                                                │
│         http://localhost:3000                               │
└─────────────────────────────────────────────────────────────┘
                         │
                         ↓
┌─────────────────────────────────────────────────────────────┐
│              BACKEND (FastAPI + Python)                      │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ Routes │ Services │ Repositories │ Business Logic    │   │
│  └──────────────────────────────────────────────────────┘   │
│                    ↓                                          │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Swiss Ephemeris │ OpenAI │ Anthropic │ Supabase     │   │
│  └──────────────────────────────────────────────────────┘   │
│              ↓                                                │
│         http://localhost:8000                               │
└─────────────────────────────────────────────────────────────┘
       │                    │                      │
       ↓                    ↓                      ↓
   ┌────────┐          ┌────────┐           ┌──────────┐
   │PostgreSQL         │ Redis  │           │Supabase  │
   │localhost:5432     │6379    │           │Storage   │
   └────────┘          └────────┘           └──────────┘
       ↓                    ↓
   ┌────────────────────────────┐
   │  Celery Worker             │
   │  Background Jobs           │
   │  - PDF Generation          │
   │  - Email Notifications     │
   │  - Report Scheduling       │
   └────────────────────────────┘
```

## Arquitectura de Capas

### 1. Presentation Layer (Frontend)
- Next.js 14 con App Router
- Clerk para autenticación
- shadcn/ui para componentes
- React Query para data fetching
- Zustand para estado global

### 2. API Layer (Backend)
- FastAPI con documentación automática
- REST API con versionado (/api/v1)
- Validación automática con Pydantic
- OpenAPI/Swagger docs

### 3. Business Logic Layer
- **Services**: Lógica de negocio
  - `AuthService`: Integración Clerk
  - `ChartService`: Cálculos astrológicos
  - `EphemerisService`: Swiss Ephemeris
  - `AIService`: OpenAI/Anthropic
  - `PDFService`: Generación de reportes

### 4. Data Access Layer
- **Repositories**: Acceso a datos
  - Pattern: Repository Pattern
  - ORM: SQLAlchemy
  - Queries tipadas

### 5. Database Layer
- PostgreSQL
- SQLAlchemy ORM
- Alembic para migraciones
- Soft deletes para auditoría

## Patrones de Diseño

### Principios SOLID
- **S**ingle Responsibility: Cada clase/función tiene una responsabilidad
- **O**pen/Closed: Abierto a extensión, cerrado a modificación
- **L**iskov Substitution: Interfaces consistentes
- **I**nterface Segregation: Interfaces específicas
- **D**ependency Inversion: Inyección de dependencias

### Patrones Implementados
- **Repository Pattern**: Abstracción de datos
- **Service Layer**: Lógica de negocio
- **Dependency Injection**: FastAPI dependencies
- **Factory Pattern**: Creación de objetos
- **Strategy Pattern**: Diferentes estrategias de AI
- **Observer Pattern**: Eventos/Celery tasks

## Estructura de Módulos

```
app/
├── api/
│   └── v1/
│       ├── auth.py       # Auth endpoints
│       ├── users.py      # User management
│       ├── charts.py     # Natal charts
│       └── interpretations.py  # AI interpretations
├── models/               # SQLAlchemy models
├── schemas/              # Pydantic schemas (request/response)
├── services/             # Business logic
├── repositories/         # Data access
├── utils/                # Utilities & helpers
└── config.py             # Configuration
```

## Flujo de Solicitud

```
1. Cliente (React)
   ↓
2. HTTP Request → FastAPI Router
   ↓
3. Pydantic Validation
   ↓
4. Authentication (Clerk)
   ↓
5. Authorization Check
   ↓
6. Service Layer (Business Logic)
   ├── Database Query (Repository)
   ├── External APIs (OpenAI, Swiss Ephemeris)
   └── Cache (Redis)
   ↓
7. Pydantic Response Schema
   ↓
8. JSON Response → Client
```

## Base de Datos - Tablas Base

```sql
-- Usuarios
users (id, clerk_id, email, name, birth_data, created_at, updated_at, deleted_at)

-- Cartas Natales
natal_charts (id, user_id, chart_data, calculated_at, created_at, updated_at)

-- Interpretaciones
interpretations (id, chart_id, interpretation_text, ai_provider, created_at)

-- PDFs Generados
pdf_reports (id, chart_id, file_url, created_at)

-- Auditoría
audit_logs (id, user_id, action, resource_type, created_at)
```

## Configuración por Entorno

### Development
- DEBUG=True
- RELOAD=True
- LOG_LEVEL=DEBUG
- DB_ECHO=True
- ENABLE_DOCS=True

### Production
- DEBUG=False
- RELOAD=False
- LOG_LEVEL=INFO
- DB_ECHO=False
- ENABLE_DOCS=False (optional)
- SSL/TLS enabled
- CORS restringido

## Seguridad

- Clerk para autenticación
- JWT tokens
- CORS configurado
- SQL Injection prevention (SQLAlchemy ORM)
- Rate limiting (próximo paso)
- Input validation (Pydantic)
- Environment variables para secrets

## Escalabilidad

- Celery para background jobs
- Redis para cache & session
- Múltiples workers
- Load balancing ready
- Stateless services
- Database indexing strategy

## Monitoreo & Logging

- Structured logging (JSON)
- Audit logs
- Error tracking (próximo: Sentry)
- Performance metrics
- Health checks endpoints

## Próximos Pasos

1. ✅ Setup Arquitectura
2. ⏭️ Modelos de Base de Datos (Detailed Design)
3. ⏭️ Implementar endpoints base
4. ⏭️ Integración Swiss Ephemeris
5. ⏭️ Sistema de Interpretaciones AI
6. ⏭️ Generación de PDFs
7. ⏭️ Sistema de subscripciones
