# AI Astrology Intelligence Platform - Setup Rápido

## Requisitos
- Docker & Docker Compose
- Git
- (Opcional) Python 3.10+ para desarrollo local

## 1. Clonar & Configurar

```bash
# Clonar repo
git clone <repo-url>
cd ai-astrology-platform

# Copiar variables de entorno
cp .env.example .env

# Editar .env con tus credenciales:
# - CLERK_SECRET_KEY
# - CLERK_PUBLISHABLE_KEY
# - OPENAI_API_KEY
# - ANTHROPIC_API_KEY
# - SUPABASE_URL / SUPABASE_KEY
nano .env
```

## 2. Levantar con Docker Compose

```bash
# Construir imágenes
docker-compose build

# Iniciar servicios
docker-compose up -d

# Ver logs
docker-compose logs -f

# Verificar salud
curl http://localhost:8000/health
curl http://localhost:3000
```

## 3. URLs

| Servicio | URL | Credenciales |
|----------|-----|--------------|
| Backend API | http://localhost:8000 | N/A |
| API Docs | http://localhost:8000/docs | N/A |
| Frontend | http://localhost:3000 | Clerk Auth |
| PostgreSQL | localhost:5432 | astrology:astrology_dev |
| Redis | localhost:6379 | N/A |

## 4. Setup Base de Datos

```bash
# Entrar al contenedor backend
docker-compose exec backend bash

# Crear migraciones (Alembic)
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head
```

## 5. Desarrollo Local (Sin Docker)

### Backend

```bash
cd backend

# Crear venv
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Variables de entorno
cp .env.example .env
nano .env

# Ejecutar
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend

# Instalar dependencias
npm install

# Variables de entorno
cp .env.example .env.local
nano .env.local

# Ejecutar
npm run dev
```

## 6. Estructura Base

- **Backend**: FastAPI con SQLAlchemy, Clerk auth, Swiss Ephemeris
- **Frontend**: Next.js 14 con Clerk, shadcn/ui, TypeScript
- **Database**: PostgreSQL con Alembic migrations
- **Cache**: Redis para Celery
- **Storage**: Supabase para PDFs

## 7. Próximos Pasos

1. ✅ Arquitectura & Setup (COMPLETADO)
2. ⏭️ Diseño de Base de Datos
3. ⏭️ Endpoints Base (Auth, Users, Charts)
4. ⏭️ Integración Swiss Ephemeris
5. ⏭️ Interpretaciones AI

## Comandos Útiles

```bash
# Parar servicios
docker-compose down

# Borrar datos
docker-compose down -v

# Rebuild específico
docker-compose build --no-cache backend

# Shell en contenedor
docker-compose exec backend bash
docker-compose exec frontend sh

# Ver variables de entorno
docker-compose config
```

## Troubleshooting

**Puerto 5432 en uso:**
```bash
lsof -i :5432
kill -9 <PID>
```

**Limpiar Docker:**
```bash
docker system prune -a
```

**Rebuild completo:**
```bash
docker-compose down -v
docker-compose build --no-cache
docker-compose up -d
```
