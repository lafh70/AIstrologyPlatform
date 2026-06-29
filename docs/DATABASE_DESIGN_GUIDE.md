# Database Design - AI Astrology Intelligence Platform

## Overview

**Platform:** PostgreSQL 15+  
**ORM:** SQLAlchemy 2.0 with type hints  
**Migrations:** Alembic with auto-detection  
**Design Pattern:** Normalized 3NF, soft deletes, audit trails, UUIDs

---

## Entity Relationship Diagram

```
┌──────────────────┐
│     USERS        │
├──────────────────┤
│ id (UUID) PK     │
│ clerk_id         │ ← Clerk authentication
│ email            │
│ name             │
│ birth_*          │ ← For chart calculations
│ subscription_tier│
│ created_at       │
│ updated_at       │
│ deleted_at       │ ← Soft delete
└────────┬─────────┘
         │
    ┌────┴─────────────────────┬──────────────────┬──────────────────┐
    │                          │                  │                  │
    ▼                          ▼                  ▼                  ▼
┌──────────────┐  ┌──────────────────┐  ┌──────────┐      ┌────────────┐
│ NATAL_CHARTS │  │  SESSIONS        │  │ PAYMENTS │      │ AUDIT_LOGS │
├──────────────┤  ├──────────────────┤  ├──────────┤      ├────────────┤
│ id (UUID) PK │  │ id (UUID) PK     │  │ id (UUID)│      │ id SERIAL  │
│ user_id FK   │  │ astrologer_id FK │  │ user_id  │      │ user_id FK │
│ chart_type   │  │ client_id        │  │ stripe_id│      │ action     │
│ planet_data  │  │ scheduled_at     │  │ amount   │      │ resource   │
│ houses (JSON)│  │ status           │  │ status   │      │ old_values │
│ aspects JSON │  │ notes            │  │ created  │      │ new_values │
│ is_public    │  │ created_at       │  │ deleted  │      │ ip_address │
│ created_at   │  │ deleted_at       │  │          │      │ created_at │
│ deleted_at   │  │                  │  │          │      └────────────┘
└──────┬───────┘  └──────────────────┘  └──────────┘
       │
   ┌───┴──────────────┬─────────────────┐
   │                  │                 │
   ▼                  ▼                 ▼
┌─────────────────┐ ┌──────────────┐ ┌──────────────┐
│INTERPRETATIONS  │ │ PDF_REPORTS  │ │ (future)     │
├─────────────────┤ ├──────────────┤ │ - Clients    │
│ id (UUID) PK    │ │ id (UUID) PK │ │ - Notes      │
│ chart_id FK     │ │ chart_id FK  │ │ - Payments   │
│ text            │ │ file_path    │ │ - Products   │
│ ai_provider     │ │ file_size    │ │              │
│ model_version   │ │ downloads    │ └──────────────┘
│ tokens_used     │ │ expires_at   │
│ created_at      │ │ created_at   │
│ deleted_at      │ │ deleted_at   │
└─────────────────┘ └──────────────┘
```

---

## Core Tables

### 1. USERS
Stores user accounts, authentication info, and birth data for natal chart calculations.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| id | UUID | PK | Unique identifier |
| clerk_id | VARCHAR(255) | UNIQUE, NOT NULL | Clerk auth integration |
| email | VARCHAR(255) | UNIQUE, NOT NULL | User email |
| name | VARCHAR(255) | NOT NULL | Full name |
| birth_date | DATE | - | Date of birth |
| birth_time | TIME | - | Time of birth (HH:MM) |
| birth_city | VARCHAR(255) | - | City where born |
| birth_lat | DECIMAL(9,6) | CHECK(-90 to 90) | Latitude |
| birth_lon | DECIMAL(9,6) | CHECK(-180 to 180) | Longitude |
| birth_timezone | VARCHAR(50) | - | e.g., 'America/New_York' |
| subscription_tier | ENUM | DEFAULT 'free' | 'free'\|'pro'\|'pro_plus'\|'professional' |
| trial_ends_at | TIMESTAMP | - | Trial expiration date |
| created_at | TIMESTAMP | NOT NULL | Account creation |
| updated_at | TIMESTAMP | NOT NULL | Last modification |
| deleted_at | TIMESTAMP | - | Soft delete flag |

**Indexes:**
- `idx_clerk_id` on clerk_id (lookup by auth ID)
- `idx_email` on email (login, uniqueness checks)
- `idx_deleted_at` on deleted_at (soft delete queries)
- `idx_subscription` on subscription_tier (metrics)

---

### 2. NATAL_CHARTS
Stores calculated natal charts and their astrological data (planets, houses, aspects).

| Column | Type | Notes |
|--------|------|-------|
| id | UUID | PK |
| user_id | UUID | FK → users |
| chart_type | ENUM | 'natal', 'transit', 'solar_return', 'lunar_return', 'progression' |
| calculated_at | TIMESTAMP | Time of calculation |
| planet_data | JSONB | `{sun: {lon: 123.45, lat: 0, speed: 1.0}, moon: {...}, ...}` |
| houses | JSONB | `{house_1: {lon: x, cusp: y}, ...}` |
| aspects | JSONB | `{sun_moon: {angle: 180, orb: 2.5, type: 'opposition'}, ...}` |
| is_public | BOOLEAN | Shareable chart? |
| chart_title | VARCHAR(255) | User-friendly name |
| created_at | TIMESTAMP | - |
| updated_at | TIMESTAMP | - |
| deleted_at | TIMESTAMP | Soft delete |

**Why JSONB for astrological data?**
- Flexibility: New planets, points, or formats don't require schema changes
- Query-able: PostgreSQL supports `@>`, `?`, `[]` operators on JSONB
- Versioning: Different ephemeris versions can coexist
- Performance: Indexed JSONB is fast enough for this use case

**Indexes:**
- `idx_user_id` on user_id (find user's charts)
- `idx_created_at` DESC (latest charts first)
- `idx_public` on is_public (shareable chart discovery)

---

### 3. INTERPRETATIONS
AI-generated interpretations for each natal chart.

| Column | Type | Notes |
|--------|------|-------|
| id | UUID | PK |
| chart_id | UUID | FK → natal_charts |
| interpretation_text | TEXT | Full AI interpretation |
| ai_provider | VARCHAR(50) | 'openai' or 'anthropic' |
| model_version | VARCHAR(50) | 'gpt-4', 'claude-3-opus', etc. |
| prompt_hash | VARCHAR(64) | SHA256(prompt) for deduplication |
| tokens_used | INTEGER | Cost tracking |
| created_at | TIMESTAMP | - |
| deleted_at | TIMESTAMP | Soft delete |

**Use cases:**
- Multiple interpretations per chart (different providers/models)
- Deduplication: Same prompt → reuse previous interpretation
- Cost tracking: Monitor API usage per user/model
- A/B testing: Compare different models

---

### 4. PDF_REPORTS
References to generated PDF reports (files stored in Supabase).

| Column | Type | Notes |
|--------|------|-------|
| id | UUID | PK |
| chart_id | UUID | FK → natal_charts |
| file_path | VARCHAR(500) | Supabase path (e.g., 'pdfs/user-id/chart-id.pdf') |
| file_size | BIGINT | Size in bytes |
| download_count | INTEGER | Usage analytics |
| is_public | BOOLEAN | Publicly shareable? |
| expires_at | TIMESTAMP | Link expiration (optional) |
| created_at | TIMESTAMP | - |
| deleted_at | TIMESTAMP | Soft delete |

**Design notes:**
- File stored in Supabase (not DB) for scalability
- DB stores only metadata + reference
- Download tracking for analytics

---

### 5. SESSIONS
Professional astrologer sessions with clients.

| Column | Type | Notes |
|--------|------|-------|
| id | UUID | PK |
| astrologer_id | UUID | FK → users (who's conducting) |
| client_id | UUID | FK → users (may be NULL for external) |
| client_email | VARCHAR(255) | Client contact (even if not registered) |
| client_name | VARCHAR(255) | Client name |
| scheduled_at | TIMESTAMP | Session date/time |
| duration_minutes | INTEGER | Default 60 |
| status | ENUM | 'scheduled', 'completed', 'cancelled', 'no_show', 'rescheduled' |
| notes | TEXT | Astrologer notes |
| follow_up_date | DATE | Next session |
| created_at | TIMESTAMP | - |
| updated_at | TIMESTAMP | - |
| deleted_at | TIMESTAMP | Soft delete |

**Use cases:**
- CRM for professional astrologers
- Calendar integration
- Client management
- Follow-up tracking

---

### 6. PAYMENTS
Payment records (Stripe integration).

| Column | Type | Notes |
|--------|------|-------|
| id | UUID | PK |
| user_id | UUID | FK → users |
| stripe_payment_id | VARCHAR(255) | Stripe reference (for reconciliation) |
| amount_cents | INTEGER | Amount in cents |
| currency | VARCHAR(3) | 'usd' (default) |
| status | ENUM | 'pending', 'succeeded', 'failed', 'refunded', 'disputed' |
| description | VARCHAR(255) | What was paid for |
| subscription_period_start | DATE | For recurring billing |
| subscription_period_end | DATE | - |
| created_at | TIMESTAMP | - |
| deleted_at | TIMESTAMP | Soft delete |

**Design notes:**
- One record per transaction (not subscription)
- Stripe ID for reconciliation
- Status tracking for webhooks
- Period dates for subscription management

---

### 7. AUDIT_LOGS
Immutable log of all user actions (for compliance, debugging, security).

| Column | Type | Notes |
|--------|------|-------|
| id | BIGSERIAL | Sequential PK (immutable) |
| user_id | UUID | FK → users (who acted) |
| action | ENUM | 'create', 'update', 'delete', 'login', 'export', 'download' |
| resource_type | VARCHAR(50) | 'user', 'chart', 'payment', etc. |
| resource_id | UUID | What was affected |
| old_values | JSONB | Before state (for updates/deletes) |
| new_values | JSONB | After state (for updates/creates) |
| ip_address | INET | Request source |
| user_agent | TEXT | Browser/client info |
| created_at | TIMESTAMP | Immutable timestamp |

**CRITICAL:** This table is **append-only** and should never be updated or deleted (except by admins for compliance).

**Indexes:**
- `idx_user` on user_id (find all actions by user)
- `idx_action` on action (filter by action type)
- `idx_resource` on (resource_type, resource_id) (find changes to specific resource)
- `idx_created_brin` BRIN on created_at (efficient time-series queries on append-only data)

---

## Design Decisions

### 1. UUIDs vs Auto-Increment Sequences
✅ **We use UUIDs** because:
- **Privacy:** Don't leak sequential IDs (e.g., "there are 15,000 users")
- **Distributed:** Can generate IDs client-side or across multiple servers
- **Sharding:** Easy to shard by UUID without ID coordination
- **Security:** Harder to guess/enumerate resources

### 2. Soft Deletes
✅ **All tables have `deleted_at`** because:
- **Compliance:** GDPR requires audit trails of deletions
- **Recovery:** Accidental deletions can be recovered
- **Data Integrity:** Foreign key references don't break
- **Queries:** Add `WHERE deleted_at IS NULL` to find active records

### 3. JSONB for Astrological Data
✅ **planet_data, houses, aspects stored as JSONB** because:
- **Flexibility:** Ephemeris formats evolve; schema doesn't need to
- **Query-ability:** PostgreSQL supports `@>`, `[]`, `?` operators
- **Versioning:** Different ephemeris versions in one column
- **Performance:** Indexed JSONB is fast enough

### 4. No Explicit Foreign Key Cascades
✅ **Foreign keys exist but no CASCADE DELETE** because:
- **Safety:** Prevents accidental data loss
- **Auditing:** Soft deletes maintain audit trail
- **Control:** App explicitly manages deletion logic

### 5. Immutable Audit Logs
✅ **`audit_logs` is append-only** because:
- **Compliance:** Tamper-proof for regulatory audits
- **Security:** Can't modify to cover tracks
- **Integrity:** Historical accuracy guaranteed

---

## Performance Considerations

### Index Strategy
1. **Foreign keys:** Always indexed (users.id for JOINs)
2. **Frequent filters:** `created_at`, `subscription_tier`, `status`
3. **Soft deletes:** `deleted_at IS NULL` indexed (partial index)
4. **Search:** `clerk_id`, `email` (unique indexes)
5. **Time-series:** BRIN index on `audit_logs.created_at` (more efficient than B-tree for append-only)

### Query Optimization
```sql
-- ✅ GOOD: Use indexes efficiently
SELECT * FROM natal_charts
WHERE user_id = $1 AND deleted_at IS NULL
ORDER BY created_at DESC;

-- ❌ BAD: No index on (user_id, deleted_at)
SELECT * FROM natal_charts
WHERE user_id = $1 OR deleted_at IS NOT NULL;
```

### JSONB Performance
```sql
-- ✅ Fast: Indexed JSONB operators
SELECT * FROM natal_charts
WHERE planet_data @> '{"sun": {"speed": 1.0}}';

-- ⚠️ Slower: Full-text search on large JSONB
SELECT * FROM natal_charts
WHERE planet_data::text LIKE '%sun%';
```

---

## Migration Strategy (Alembic)

```bash
# Initial schema creation
alembic revision --autogenerate -m "Initial schema"
alembic upgrade head

# Add a column
alembic revision --autogenerate -m "Add birth_timezone to users"
alembic upgrade head

# Rollback (development only)
alembic downgrade -1
```

---

## Backup & Disaster Recovery

```bash
# Full backup
pg_dump astrology_db > backup.sql

# Restore
psql astrology_db < backup.sql

# Point-in-time recovery (requires WAL archiving)
pg_basebackup -D /path/to/backup -Ft -z
```

---

## Summary

**7 core tables** supporting:
- ✅ User management + auth integration
- ✅ Natal chart storage + flexible astrological data
- ✅ AI interpretations + cost tracking
- ✅ PDF report generation
- ✅ Professional CRM (sessions)
- ✅ Payment processing
- ✅ Comprehensive audit trail

**Next steps:**
1. ✅ Database design (THIS)
2. ⏭️ Create migrations (Alembic)
3. ⏭️ SQLAlchemy models
4. ⏭️ API endpoints (CRUD)
5. ⏭️ Integrate Swiss Ephemeris
6. ⏭️ AI interpretation engine
