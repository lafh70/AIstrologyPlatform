# Quick Start - AI Astrology Platform

## 1️⃣ Clone & Setup

```bash
# Clone repo into backend, frontend folders según structure
cd AIstrologyPlatform

# Copy environment
cp .env.example .env

# Edit .env with your keys
nano .env
```

## 2️⃣ Docker

```bash
# Start everything
docker-compose up -d

# Check health
curl http://localhost:8000/health
curl http://localhost:3000
```

## 3️⃣ Access

| Service | URL |
|---------|-----|
| Backend | http://localhost:8000 |
| API Docs | http://localhost:8000/docs |
| Frontend | http://localhost:3000 |

## 4️⃣ Local Dev (No Docker)

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## 📁 Structure

- **backend/**: FastAPI + SQLAlchemy + Clerk + Ephemeris
- **frontend/**: Next.js 14 + TypeScript + Tailwind
- **docs/**: Architecture & design docs
- **docker-compose.yml**: Services orchestration
- **.env.example**: Template variables

## 🔧 Next Steps

1. ✅ Setup & Architecture
2. ⏭️ Database Design
3. ⏭️ API Base Endpoints
4. ⏭️ Swiss Ephemeris Integration
5. ⏭️ AI Interpretations

## 📚 Files

- `README.md` — Full setup guide
- `docs/ARCHITECTURE.md` — Technical design
- `docs/PROJECT_STRUCTURE.md` — Folder layout
