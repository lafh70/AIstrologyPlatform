# NEXT STEPS - Checklist Exacto

**Objetivo:** Deploy MVP a producción en 48h + buscar 100 early users en 2 semanas

---

## FASE 1: SETUP KEYS (4h)

### 1. Clerk (Autenticación)
```
1. Ir a https://clerk.com
2. Signup (free tier: 10K MAU)
3. Create application
4. Copiar:
   - CLERK_SECRET_KEY
   - CLERK_PUBLISHABLE_KEY
   - NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY
5. Guardar en .env.local
```

### 2. OpenAI (IA Interpretaciones)
```
1. Ir a https://platform.openai.com/account/api-keys
2. Login con tu cuenta
3. Create new secret key
4. Copiar: OPENAI_API_KEY
5. Set billing limit ($20 para MVP testing)
6. Guardar en .env
```

### 3. Anthropic (IA Alternativa)
```
1. Ir a https://console.anthropic.com
2. Create API key
3. Copiar: ANTHROPIC_API_KEY
4. Guardar en .env
```

### 4. Stripe (Pagos)
```
1. Ir a https://stripe.com
2. Signup
3. Go to API keys (test mode)
4. Copiar:
   - STRIPE_SECRET_KEY
   - STRIPE_PUBLISHABLE_KEY
   - STRIPE_WEBHOOK_SECRET
5. Guardar en .env
```

### 5. Supabase (Storage para PDFs)
```
1. Ir a https://supabase.com
2. Create project
3. Copy:
   - SUPABASE_URL
   - SUPABASE_KEY
4. Create bucket "astrology-pdfs"
5. Guardar en .env
```

### 6. .env File Template
```bash
# Backend (.env)
ENVIRONMENT=production
LOG_LEVEL=INFO
DATABASE_URL=postgresql://user:pass@host/db
REDIS_URL=redis://host:6379
CLERK_SECRET_KEY=sk_live_xxx
OPENAI_API_KEY=sk-xxx
ANTHROPIC_API_KEY=sk-ant-xxx
STRIPE_SECRET_KEY=sk_live_xxx
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_KEY=eyJxxx
SECRET_KEY=your-secret-key
```

---

## FASE 2: DEPLOY BACKEND (2h)

### 1. Railway Setup
```bash
# Install CLI
npm install -g @railway/cli

# Login
railway login

# Create project
cd backend
railway init

# Deploy
railway up
```

### 2. Verificar Deploy
```bash
# Get URL
railway status

# Test endpoint
curl https://your-railway-app.up.railway.app/health

# Check logs
railway logs
```

### 3. Database en Railway
```bash
# Crear PostgreSQL addon
railway add postgres

# Run migrations
railway run alembic upgrade head

# Verify
railway run psql -c "\dt"
```

---

## FASE 3: DEPLOY FRONTEND (1h)

### 1. Vercel Setup
```bash
# Install CLI
npm install -g vercel

# Login
vercel login

# Deploy
cd frontend
vercel --prod
```

### 2. Environment Variables en Vercel
```
1. Go to Settings → Environment Variables
2. Add:
   NEXT_PUBLIC_API_URL=https://your-railway-app.up.railway.app/api/v1
   NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=pk_live_xxx
3. Redeploy
```

### 3. Test Frontend
```bash
# Open
https://your-vercel-app.vercel.app

# Should see login form (Clerk)
```

---

## FASE 4: DOMINIO (1h)

### 1. Comprar Dominio
```
Opciones:
- Namecheap.com ($9/año)
- Google Domains ($12/año)
- Cloudflare ($10/año)

Nombre sugerido:
- aiastrologyapp.com
- cosmiccharts.ai
- astrologyai.io
```

### 2. Apuntar DNS a Vercel
```
1. En registrador, ir a DNS settings
2. Buscar instrucciones para Vercel
3. Cambiar nameservers a Vercel
4. En Vercel: Project Settings → Domains → Add domain
5. Esperar 24h para propagación
```

### 3. HTTPS Automático
```bash
# Vercel automáticamente genera certificado SSL
# Debería estar active en 10 minutos
```

---

## FASE 5: TESTING (1h)

### Checklist de Endpoints

```bash
# 1. Health check
curl https://your-domain.com/api/v1/health

# 2. Crear usuario (necesitas Clerk token primero)
# Ir a https://your-domain.com → Sign up con email
# Copiar token del navegador (DevTools → Application → Cookies)

# 3. Get current user
curl -H "Authorization: Bearer TOKEN" \
  https://your-domain.com/api/v1/users/me

# 4. Create chart
curl -X POST https://your-domain.com/api/v1/charts \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "birth_date": "1990-05-15",
    "birth_time": "14:30:00",
    "birth_city": "New York",
    "birth_lat": 40.7128,
    "birth_lon": -74.0060,
    "chart_type": "natal"
  }'

# 5. List charts
curl -H "Authorization: Bearer TOKEN" \
  https://your-domain.com/api/v1/charts
```

---

## FASE 6: MONITOREO (ONGOING)

### Setup Alertas

```
Railway:
- Settings → Alerts → Email on crashes

Vercel:
- Settings → Alerts → Email on deployments

Sentry (Optional, FREE):
1. Go to https://sentry.io
2. Create project (Python)
3. Add to requirements.txt: sentry-sdk
4. Add a main.py:
   import sentry_sdk
   sentry_sdk.init("your-sentry-dsn")
```

---

## FASE 7: EARLY USERS (Week 1-2)

### Día 1: Post en Comunidades

```
1. Reddit:
   - r/astrology (post: "I built an AI astrology app")
   - r/tarot
   - r/spirituality
   - Include: link + screenshot

2. Discord Servers:
   - Astrology servers (search "astrology discord")
   - Post: "New AI tool for natal charts"
   - Include: link + Google Form

3. Twitter/X:
   - Post thread explaining app
   - Include: screenshots + link
   - Hashtags: #astrology #ai #app

4. LinkedIn:
   - Post about building for astrology pros
   - Target astrologers
```

### Google Form (Recopilar Feedback)

```
1. Create form: forms.google.com
2. Questions:
   - What's your email?
   - How did you find us?
   - What do you think?
   - What's missing?
   - Would you pay for this?

3. Share link en todos lados
4. Review respuestas diariamente
```

### Objetivo Week 1-2
- 100+ signups
- 20+ daily active users
- 10+ chart creations
- Feedback en Google Form

---

## CHECKLIST FINAL (Hazlo HOY)

### Paso 1: Obtener Keys (1h)
- [ ] Clerk keys
- [ ] OpenAI key
- [ ] Anthropic key
- [ ] Stripe keys
- [ ] Supabase keys
- [ ] Crear .env con todas

### Paso 2: Deploy Backend (1h)
- [ ] Railway account
- [ ] `railway init` + `railway up`
- [ ] PostgreSQL addon
- [ ] Migrations: `railway run alembic upgrade head`
- [ ] Test: `curl /health`

### Paso 3: Deploy Frontend (30min)
- [ ] Vercel account
- [ ] `vercel --prod`
- [ ] Add env variables
- [ ] Redeploy
- [ ] Test: Open URL

### Paso 4: Dominio (30min)
- [ ] Comprar dominio
- [ ] Apuntar DNS a Vercel
- [ ] Esperar propagación
- [ ] Test: `curl https://your-domain/health`

### Paso 5: First User (15min)
- [ ] Sign up con tu email
- [ ] Create natal chart (tu fecha de nacimiento)
- [ ] Test interpretation
- [ ] Test PDF export

### Paso 6: Monitoreo (15min)
- [ ] Railway alerts
- [ ] Vercel alerts
- [ ] Google Analytics setup

### Paso 7: Launch! (2h)
- [ ] Post en Reddit
- [ ] Post en Discord
- [ ] Tweet en Twitter
- [ ] Crear Google Form
- [ ] Share link everywhere

---

## Comandos Rápidos

```bash
# Ver todos los files que necesitas
cd /AIstrologyPlatform
ls -la

# Levantar local (si quieres testear antes de deploy)
docker-compose up -d
docker-compose logs -f backend

# Kill everything
docker-compose down -v
```

---

## Tiempos Realistas

```
Phase 1 (Keys): 1-2h (si tienes internet rápido)
Phase 2 (Backend): 1-2h (si no hay errores)
Phase 3 (Frontend): 30min
Phase 4 (Dominio): 30min
Phase 5 (Testing): 30min
Phase 6 (Monitoreo): 30min
Phase 7 (Launch): 2h

TOTAL: 6-8h de trabajo real

Esto te deja para mañana ya en producción.
```

---

## Si Algo Falla

### Railway no despliega
```bash
# Check logs
railway logs

# Redeploy
railway up --force

# Common issues:
# - requirements.txt con error
# - DATABASE_URL mal configurada
# - PORT no es 8000
```

### Frontend no conecta a backend
```bash
# Check:
1. NEXT_PUBLIC_API_URL en .env.local (debe ser full URL)
2. CORS en FastAPI (debe permitir tu dominio)
3. Fetch en navegador: DevTools → Network → Ver request
```

### Clerk no funciona
```bash
# Verificar:
1. Keys correctas en .env
2. Domain configurado en Clerk dashboard
3. Redirect URLs configuradas
```

---

## ✨ Éxito = 

- Backend running en Railway ✅
- Frontend running en Vercel ✅
- Dominio apuntando correctamente ✅
- Puedes sign up y crear charts ✅
- Tienes 50+ early users ✅

**Eso es MVP listo. A partir de ahí es validación y iteración.**

---

## Preguntas?

Mensajea si algo falla.

**Siguiente:** Ejecuta este checklist. Toma screenshots del deploy.
