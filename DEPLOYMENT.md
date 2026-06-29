# DEPLOYMENT GUIDE - Production Ready

**Tiempo:** 4-6 horas  
**Costo:** ~$30/mes (Railway $5 + Vercel $0 + Dominio $10 + APIs pay-as-you-go)

---

## ARQUITECTURA PRODUCCIÓN

```
┌─────────────────────────────┐
│   Domain (Cloudflare DNS)   │
│   your-domain.com           │
└──────────┬──────────────────┘
           │
    ┌──────┴───────┐
    │              │
┌───▼──────┐  ┌────▼──────┐
│  Vercel  │  │  Railway   │
│Frontend  │  │  Backend   │
└───┬──────┘  └────┬───────┘
    │              │
    │         ┌────▼────┐
    │         │PostgreSQL
    │         │Supabase
    │         │Redis
    └─────────┘
```

---

## 1. DATABASE SETUP (Railway PostgreSQL)

### Create
```bash
# Railway console
railway add postgres

# Get connection string
railway env  # Copiar DATABASE_URL
```

### Migrate
```bash
# SSH a Railway
railway shell

# Run migrations
cd /app
alembic upgrade head

# Verify
psql $DATABASE_URL -c "\dt"
```

### Backup
```bash
# Automatic backups: Railway → Settings → Backups
# Configura para daily automatic backup
```

---

## 2. BACKEND DEPLOYMENT (Railway)

### Pre-Deploy Checklist
```bash
# 1. Verify structure
ls backend/
# Debe tener: main.py, requirements.txt, Dockerfile, .env.example

# 2. Verify dependencies
grep -E "fastapi|sqlalchemy|pydantic" backend/requirements.txt

# 3. Test locally
docker-compose up backend
curl http://localhost:8000/health

# 4. Commit to git
git add .
git commit -m "Ready for production"
git push origin main
```

### Deploy Process
```bash
# 1. Install Railway CLI
npm install -g @railway/cli

# 2. Login
railway login

# 3. Link to GitHub
railway init
# Selecciona tu repo

# 4. Add services
railway add postgres
railway add redis

# 5. Configure env
railway env add ENVIRONMENT production
railway env add LOG_LEVEL INFO
# ... add all keys from .env

# 6. Deploy
railway up

# 7. Get URL
railway status
# URL: https://your-app.up.railway.app
```

### Post-Deploy
```bash
# 1. Test endpoint
curl https://your-app.up.railway.app/health

# 2. Check logs
railway logs

# 3. Monitor
railway status

# 4. Setup alerts
railway notifications --on-crash
```

### Environment Variables
```bash
# En Railway: Variables
ENVIRONMENT=production
LOG_LEVEL=INFO
DATABASE_URL=postgresql://...  # Auto from postgres addon
REDIS_URL=redis://...  # Auto from redis addon
CLERK_SECRET_KEY=sk_live_xxx
CLERK_PUBLISHABLE_KEY=pk_live_xxx
OPENAI_API_KEY=sk-xxx
ANTHROPIC_API_KEY=sk-ant-xxx
STRIPE_SECRET_KEY=sk_live_xxx
STRIPE_WEBHOOK_SECRET=whsec_xxx
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_KEY=eyJxxx
SECRET_KEY=generate-random-string
API_V1_STR=/api/v1
PROJECT_NAME=AI Astrology Intelligence Platform
```

---

## 3. FRONTEND DEPLOYMENT (Vercel)

### Pre-Deploy
```bash
# 1. Verify Next.js structure
ls frontend/
# package.json, tsconfig.json, app/, public/

# 2. Build locally
cd frontend
npm install
npm run build

# 3. No errors?
npm run start

# 4. Test auth flow
# Should see Clerk login form
```

### Deploy Process
```bash
# 1. Install Vercel CLI
npm install -g vercel

# 2. Login
vercel login

# 3. Deploy
cd frontend
vercel --prod
# Follow prompts

# 4. Get URL
# vercel.com shows: your-app.vercel.app
```

### Environment Variables in Vercel
```
Go to: Project Settings → Environment Variables

Add:
NEXT_PUBLIC_API_URL=https://your-railway-app.up.railway.app/api/v1
NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=pk_live_xxx

Then: Redeploy
```

### Custom Domain
```bash
# In Vercel: Settings → Domains
# Add: your-domain.com
# Follow DNS instructions

# In Registrar:
# Change nameservers to Vercel's or use CNAME
```

---

## 4. DATABASE MIGRATIONS

### Initialize Alembic (first time only)
```bash
cd backend
alembic init migrations
```

### Auto-generate Migration
```bash
alembic revision --autogenerate -m "Initial schema"
```

### Review Migration File
```bash
cat migrations/versions/xxx_initial_schema.py
# Verify changes look correct
```

### Apply Migration
```bash
# Locally
alembic upgrade head

# In Railway
railway run alembic upgrade head
```

### Rollback (if needed)
```bash
alembic downgrade -1
```

---

## 5. MONITORING & LOGGING

### Railway Logs
```bash
# Stream logs
railway logs -f

# Filter by level
railway logs --level error

# Export logs
railway logs > backup.txt
```

### Error Tracking (Optional: Sentry)
```bash
# 1. Create account: sentry.io
# 2. Create project (Python)
# 3. Add to requirements.txt:
pip install sentry-sdk

# 4. In main.py:
import sentry_sdk
sentry_sdk.init("your-sentry-dsn")

# 5. Deploy & test
```

### Performance Monitoring
```bash
# Railway: Metrics tab
# Check: CPU, Memory, Requests, Response Time

# Vercel: Analytics
# Check: Web Vitals, Traffic
```

---

## 6. STRIPE WEBHOOKS

### Setup Webhook Endpoint
```bash
# In Stripe Dashboard: Webhooks
# Add endpoint: https://your-domain.com/api/v1/payments/webhook

# Events to listen:
- charge.succeeded
- charge.failed
- customer.subscription.updated
- customer.subscription.deleted
```

### Test Webhook Locally
```bash
# Install stripe CLI
brew install stripe/stripe-cli/stripe

# Login
stripe login

# Listen to webhooks
stripe listen --forward-to localhost:8000/api/v1/payments/webhook

# Trigger test event
stripe trigger charge.succeeded
```

### Deploy Webhook Handler
```python
# In api_v1_payments.py:
@router.post("/webhook")
async def stripe_webhook(request: Request, db: Session = Depends(get_db)):
    """Handle Stripe events."""
    # Already implemented in code
```

---

## 7. TESTING PRODUCTION

### Endpoints Checklist
```bash
# Health
curl https://your-domain.com/api/v1/health
# Expected: {"status": "ok", ...}

# User signup (via Clerk UI)
# Then test protected endpoint:
curl -H "Authorization: Bearer YOUR_TOKEN" \
  https://your-domain.com/api/v1/users/me
# Expected: {user data}

# Create chart
curl -X POST https://your-domain.com/api/v1/charts \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{"birth_date": "1990-05-15", ...}'
# Expected: 201 with chart data

# Generate interpretation
curl -X POST https://your-domain.com/api/v1/charts/{id}/interpret \
  -H "Authorization: Bearer YOUR_TOKEN"
# Expected: Interpretation text

# Export PDF
curl -X POST https://your-domain.com/api/v1/charts/{id}/export-pdf \
  -H "Authorization: Bearer YOUR_TOKEN"
# Expected: PDF URL

# Create session
curl -X POST https://your-domain.com/api/v1/sessions \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{"client_email": "...", ...}'
# Expected: Session created
```

### Load Test (Optional)
```bash
# Using Apache Bench
ab -n 100 -c 10 https://your-domain.com/api/v1/health

# Using k6
k6 run load-test.js
```

---

## 8. PRODUCTION SETTINGS

### Backend Settings
```bash
# In .env (production values)
ENVIRONMENT=production
LOG_LEVEL=INFO  # Not DEBUG
DEBUG=False
DB_ECHO=False  # Don't log SQL queries
ENABLE_METRICS=True
ENABLE_DOCS=True  # or False if you want to hide /docs

# CORS settings
ALLOWED_ORIGINS=["https://your-domain.com"]
```

### Frontend Settings
```bash
# In next.config.js
productionBrowserSourceMaps: false  # Smaller builds
swcMinify: true  # Faster builds
```

### Security Headers (Vercel)
```bash
# In vercel.json
{
  "headers": [
    {
      "source": "/(.*)",
      "headers": [
        {
          "key": "X-Frame-Options",
          "value": "SAMEORIGIN"
        },
        {
          "key": "X-Content-Type-Options",
          "value": "nosniff"
        }
      ]
    }
  ]
}
```

---

## 9. DOMAINS & SSL

### Setup Domain (Cloudflare)
```bash
# 1. Buy domain (Namecheap, Google Domains, etc)

# 2. Change nameservers to Cloudflare:
   - Cloudflare creates free DNS
   - Points to Vercel

# 3. In Cloudflare: Add CNAME record
   Type: CNAME
   Name: @ (or www)
   Target: cname.vercel-dns.com
   TTL: Auto

# 4. In Vercel: Settings → Domains → Add your-domain.com
   Follow instructions

# 5. SSL: Automatic (Vercel creates cert in 10 min)
```

### SSL Certificate
```bash
# Vercel: Automatic SSL
# Railway: Let's Encrypt (automatic)

# Verify:
curl -I https://your-domain.com
# Should show: 200 OK with SSL certificate
```

---

## 10. BACKUP & DISASTER RECOVERY

### Database Backups
```bash
# Railway: Auto daily backups
# Settings → Backups → Enable daily

# Manual backup
railway run pg_dump $DATABASE_URL > backup.sql

# Restore
railway run psql $DATABASE_URL < backup.sql
```

### Code Backups
```bash
# Already on GitHub (git)
# Just make sure you push regularly
git push origin main
```

### Environment Variables Backup
```bash
# Export from Railway
railway env > .env.backup

# Store securely (not in git)
# e.g., in 1Password or similar
```

---

## 11. SCALING (Future)

### When You Need More Power
```bash
Railway:
- Increase resources: Settings → Resources
- More CPU/Memory available

Vercel:
- Enterprise plan for advanced features
- But free tier handles most MVPs

Database:
- Railway PostgreSQL can scale
- Or upgrade to dedicated server
```

### Performance Optimization
```bash
# Cache with Redis (already in docker-compose)
# Add caching layer to API responses

# CDN for assets
# Vercel automatically uses global CDN

# Database indexes
# Already configured in models.py
```

---

## TROUBLESHOOTING

### Railway Deployment Failed
```bash
# Check logs
railway logs

# Common issues:
1. requirements.txt error → pip install locally to test
2. Missing env var → railway env check
3. Port wrong → ensure main.py uses port 8000
4. Import error → check if packages installed

# Redeploy
railway up --force
```

### Vercel Deployment Failed
```bash
# Check build logs
vercel logs

# Common issues:
1. next.config.js syntax error
2. Missing env vars in .env.local
3. TypeScript errors → npm run build locally

# Redeploy
vercel --prod --force
```

### Domain Not Resolving
```bash
# Check DNS:
nslookup your-domain.com
dig your-domain.com

# TTL can take up to 48h to propagate
# Use whatsmydns.net to check globally

# Cloudflare tip:
# Enable Caching Rules for faster propagation
```

### CORS Errors
```bash
# In backend/config.py, update ALLOWED_ORIGINS:
ALLOWED_ORIGINS = [
    "https://your-domain.com",
    "https://www.your-domain.com",
]

# Redeploy backend
```

---

## FINAL CHECKLIST

Before launch:
- [ ] Database migrations run successfully
- [ ] All endpoints tested and working
- [ ] Clerk authentication working
- [ ] Stripe webhooks configured
- [ ] Environment variables set in Railway & Vercel
- [ ] Domain resolving correctly
- [ ] SSL certificate active
- [ ] Logs monitoring set up
- [ ] Error tracking (Sentry) configured
- [ ] Backups enabled

Once live:
- [ ] Monitor for first 24h continuously
- [ ] Check logs hourly
- [ ] Test critical endpoints
- [ ] Be ready to rollback if needed

---

## TIME ESTIMATE

```
Database setup: 30 min
Backend deploy: 30 min
Frontend deploy: 30 min
Domain setup: 30 min
Testing: 30 min
Monitoring setup: 30 min

TOTAL: 3 hours

Then: 2-4h waiting for DNS propagation + testing
```

You're ready. Deploy it.
