# Step 2: Database Design - Complete

## ✅ Deliverables

### 1. **SQL Schema** (`docs/DATABASE_SCHEMA.sql`)
- Complete DDL for all 7 tables
- Enums, constraints, indexes, triggers
- Alembic-ready (copy-paste compatible)

### 2. **Design Guide** (`docs/DATABASE_DESIGN_GUIDE.md`)
- ER diagram (ASCII)
- Detailed table documentation
- Design decisions & rationale
- Performance considerations
- Query optimization patterns

### 3. **SQLAlchemy Models** (`backend/models.py`)
- Type-safe models with relationships
- All constraints & indexes defined
- Ready for FastAPI
- Alembic auto-generation compatible

### 4. **Setup Instructions** (`docs/DATABASE_SETUP.md`)
- PostgreSQL installation
- Database creation
- Alembic initialization
- Migration workflow
- Backup/restore procedures
- Troubleshooting

---

## Schema Overview

### 7 Core Tables

| Table | Purpose | Rows |
|-------|---------|------|
| **users** | Accounts, auth, birth data | 10K-100K |
| **natal_charts** | Calculated charts (JSONB) | 50K-500K |
| **interpretations** | AI-generated text | 50K-500K |
| **pdf_reports** | Report metadata & links | 50K-500K |
| **sessions** | Professional CRM | 1K-10K |
| **payments** | Payment transactions | 5K-50K |
| **audit_logs** | Immutable action log | 100K-1M |

### Key Features

✅ **UUIDs** for privacy & sharding  
✅ **Soft deletes** for compliance & recovery  
✅ **JSONB** for flexible astrological data  
✅ **Audit logs** for security & debugging  
✅ **Indexes** optimized for queries  
✅ **Constraints** for data integrity  
✅ **Relationships** properly typed  

---

## Quick Start

```bash
# 1. Create database
createdb -U postgres astrology_db

# 2. Install Python dependencies
cd backend
pip install -r requirements.txt

# 3. Initialize Alembic
alembic init migrations

# 4. Create initial migration
alembic revision --autogenerate -m "Initial schema"

# 5. Apply schema
alembic upgrade head

# 6. Verify
psql -U postgres -d astrology_db -c "\dt"
```

---

## Design Decisions Explained

### 1. Why JSONB for Astrological Data?

```json
// No schema changes when format evolves
{
  "sun": {"lon": 123.45, "lat": 0, "speed": 1.0, "retro": false},
  "moon": {"lon": 45.67, "lat": 5.2, ...},
  ...
}
```

✅ Flexible schema evolution  
✅ Queryable with PostgreSQL operators  
✅ Fast with B-tree indexes  

### 2. Why Soft Deletes?

```sql
-- Find active records
SELECT * FROM users WHERE deleted_at IS NULL;

-- Recover deleted data
SELECT * FROM users WHERE deleted_at IS NOT NULL;

-- Audit trail preserved
SELECT resource_id, action FROM audit_logs WHERE resource_id = $1;
```

✅ GDPR compliance  
✅ Accidental deletion recovery  
✅ Audit history preserved  

### 3. Why No CASCADE DELETE?

```python
# App controls deletion logic
def delete_user(user_id):
    # Soft delete user
    user.deleted_at = datetime.now()
    
    # Cascade soft-delete to related records
    for chart in user.natal_charts:
        chart.deleted_at = datetime.now()
    
    db.commit()
```

✅ Prevents accidental data loss  
✅ Explicit control  
✅ Audit trail for all deletions  

### 4. Immutable Audit Logs

```sql
-- Append-only log
INSERT INTO audit_logs (user_id, action, resource_type, ...)
VALUES ('user-123', 'create', 'natal_chart', ...);

-- Never modified after creation
-- BRIN index for efficient time-series queries
SELECT * FROM audit_logs 
WHERE created_at > NOW() - INTERVAL '30 days'
ORDER BY created_at DESC;
```

✅ Tamper-proof  
✅ Compliance-ready  
✅ Performance optimized with BRIN  

---

## Performance Metrics (Estimated)

### Query Performance

| Query | Index | Time |
|-------|-------|------|
| Find user by email | `idx_email` | <1ms |
| Get user's charts | `idx_user_id` | <5ms |
| Latest charts | `idx_created_at` | <10ms |
| Audit log by date | `idx_created_brin` | <50ms |

### Storage (per 1M users)

| Table | Size |
|-------|------|
| users | ~200MB |
| natal_charts (5/user avg) | ~2GB |
| interpretations (5/chart) | ~3GB |
| pdf_reports | ~200MB |
| audit_logs | ~5GB |
| **Total** | **~10GB** |

---

## File Structure

```
AIstrologyPlatform/
├── backend/
│   ├── models.py           ← SQLAlchemy models
│   ├── requirements.txt     ← Dependencies (includes sqlalchemy, alembic)
│   └── migrations/          ← Alembic migrations (auto-generated)
│
└── docs/
    ├── DATABASE_SCHEMA.sql   ← Complete SQL DDL
    ├── DATABASE_DESIGN_GUIDE.md ← Full documentation
    └── DATABASE_SETUP.md     ← Setup instructions
```

---

## Next Steps (Step 3)

1. ✅ Database Design (THIS)
2. ⏭️ **API Endpoints** (CRUD operations)
   - GET /api/v1/charts/{id}
   - POST /api/v1/charts/create
   - PUT /api/v1/charts/{id}
   - DELETE /api/v1/charts/{id}
   - + endpoints for all tables

---

## Files to Review

1. **Start here:** `docs/DATABASE_DESIGN_GUIDE.md` (high-level overview)
2. **For setup:** `docs/DATABASE_SETUP.md` (step-by-step)
3. **For code:** `backend/models.py` (ready-to-use)
4. **For SQL:** `docs/DATABASE_SCHEMA.sql` (direct import)

---

## Assumptions & Constraints

### Assumptions

- PostgreSQL 15+ with uuid-ossp extension
- psycopg2 as database driver (Python)
- Alembic for migrations
- SQLAlchemy 2.0 as ORM

### Constraints

- Max chart size: ~1MB (JSONB can store larger)
- Audit logs: append-only (no updates allowed)
- Soft deletes required (no hard deletes in prod)
- Foreign keys defined but no CASCADE (explicit deletion)

---

## Troubleshooting

**Problem:** Extension not found
```bash
# Solution: Create extensions manually
psql -U astrology -d astrology_db
CREATE EXTENSION "uuid-ossp";
CREATE EXTENSION "pgcrypto";
```

**Problem:** Alembic can't find models
```bash
# Solution: Edit migrations/env.py
from app.models import Base
target_metadata = Base.metadata
```

**Problem:** Migration conflicts
```bash
# Solution: Merge or rebase
alembic merge <rev1> <rev2>
alembic downgrade base && alembic upgrade head
```

---

## Success Criteria

✅ All 7 tables created with correct schema  
✅ All indexes applied  
✅ All constraints active  
✅ Alembic migrations working  
✅ SQLAlchemy models loadable  
✅ Test data inserted successfully  

---

## Time Estimate

- Setup (from scratch): **30 min**
- Verification: **10 min**
- Total: **40 min**

Ready for Step 3? Next: **API Endpoints & CRUD Operations**
