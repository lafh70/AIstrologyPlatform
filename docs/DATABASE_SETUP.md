# Database Setup Guide

## Quick Start

```bash
# 1. Create database
createdb -U postgres astrology_db

# 2. Set environment variable
export DATABASE_URL="postgresql://astrology:astrology_dev@localhost:5432/astrology_db"

# 3. Initialize Alembic (first time only)
cd backend
alembic init migrations

# 4. Create initial migration
alembic revision --autogenerate -m "Initial schema"

# 5. Apply migrations
alembic upgrade head

# 6. Verify
psql -U postgres -d astrology_db -c "\dt"
```

---

## Step-by-Step Setup

### 1. PostgreSQL Installation

**macOS:**
```bash
brew install postgresql@15
brew services start postgresql@15
```

**Ubuntu/Debian:**
```bash
sudo apt-get install postgresql postgresql-contrib
sudo systemctl start postgresql
```

**Windows:**
Download from https://www.postgresql.org/download/windows/

### 2. Create Database & User

```sql
-- Connect as postgres user
psql -U postgres

-- Create database
CREATE DATABASE astrology_db OWNER astrology;

-- Create user
CREATE USER astrology WITH PASSWORD 'astrology_dev';

-- Grant privileges
ALTER ROLE astrology SET client_encoding TO 'utf8';
ALTER ROLE astrology SET default_transaction_isolation TO 'read committed';
ALTER ROLE astrology SET default_transaction_deferrable TO on;
ALTER ROLE astrology SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE astrology_db TO astrology;

-- Exit
\q
```

### 3. Enable Extensions

```bash
# Connect as astrology user
psql -U astrology -d astrology_db

# Enable required extensions
CREATE EXTENSION "uuid-ossp";
CREATE EXTENSION "pgcrypto";

# Verify
\dx
```

### 4. Alembic Setup

```bash
cd backend

# Initialize Alembic (first time only)
alembic init migrations

# Configure sqlalchemy.url in alembic.ini
# Change this line:
# sqlalchemy.url = driver://user:password@localhost/dbname
# To:
# sqlalchemy.url = postgresql+psycopg2://astrology:astrology_dev@localhost/astrology_db
```

**Edit `migrations/env.py`:**

```python
# Around line 20, replace:
# from myapp import Base
# target_metadata = Base.metadata

# With:
from app.models import Base
target_metadata = Base.metadata
```

### 5. Create Initial Migration

```bash
# Auto-generate schema from models.py
alembic revision --autogenerate -m "Initial schema"

# Review the generated migration file
# migrations/versions/<timestamp>_initial_schema.py

# Apply migration
alembic upgrade head
```

### 6. Verify Schema

```bash
# Check tables
psql -U astrology -d astrology_db
\dt

# Check specific table
\d users

# Exit
\q
```

---

## Alembic Workflow

### Create a Migration

```bash
# Auto-generate (recommended)
alembic revision --autogenerate -m "Add new column to users"

# Manual (for complex changes)
alembic revision -m "Custom migration"
```

### Review Migration File

Before applying, review `migrations/versions/<timestamp>_*.py`

```python
def upgrade() -> None:
    # Code to apply change
    op.add_column('users', sa.Column('new_column', sa.String(255)))

def downgrade() -> None:
    # Code to rollback change
    op.drop_column('users', 'new_column')
```

### Apply Migration

```bash
# Latest
alembic upgrade head

# Specific version
alembic upgrade 123abc456def

# Show current version
alembic current

# Show history
alembic history
```

### Rollback

```bash
# Previous version
alembic downgrade -1

# Specific version
alembic downgrade 123abc456def

# All (empty)
alembic downgrade base
```

---

## Common Tasks

### Add a Column to Users

```bash
alembic revision --autogenerate -m "Add phone_number to users"
```

Generated file will contain:
```python
def upgrade():
    op.add_column('users', sa.Column('phone_number', sa.String(20)))

def downgrade():
    op.drop_column('users', 'phone_number')
```

### Create a New Table

Add to `models.py`:
```python
class NewTable(Base, BaseModel):
    __tablename__ = "new_table"
    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=func.uuid_generate_v4())
    # ... other columns
```

Then:
```bash
alembic revision --autogenerate -m "Create new_table"
alembic upgrade head
```

### Add an Index

```python
# In models.py
__table_args__ = (
    Index("idx_new_index", "column_name"),
)
```

Then:
```bash
alembic revision --autogenerate -m "Add index to table"
alembic upgrade head
```

### Rename a Column

```bash
alembic revision -m "Rename column"
```

Then edit the migration file:
```python
def upgrade():
    op.alter_column('table_name', 'old_name', new_column_name='new_name')

def downgrade():
    op.alter_column('table_name', 'new_name', new_column_name='old_name')
```

### Drop a Column (Soft Delete)

⚠️ **For user data**: Use soft deletes, don't drop columns!

```python
# Add deleted_at instead
def upgrade():
    op.add_column('table_name', sa.Column('deleted_at', sa.DateTime))
```

---

## Backup & Restore

### Full Backup

```bash
# Compressed SQL dump
pg_dump -U astrology astrology_db | gzip > backup_$(date +%Y%m%d_%H%M%S).sql.gz

# Binary backup (faster for large DBs)
pg_basebackup -U astrology -D /path/to/backup -Ft -z
```

### Restore

```bash
# From SQL dump
psql -U astrology -d astrology_db < backup.sql

# From gzipped dump
gunzip -c backup.sql.gz | psql -U astrology -d astrology_db

# From binary backup
pg_basebackup -r /path/to/backup
```

---

## Data Integrity

### Enable Foreign Key Constraints

```sql
-- Already enabled by default in PostgreSQL
-- Verify:
SHOW constraint_exclusion;
```

### Check Constraints

```sql
-- View all constraints
SELECT * FROM information_schema.table_constraints
WHERE table_name = 'users';
```

### Indexes

```sql
-- List all indexes
\di

-- Analyze index usage
SELECT * FROM pg_stat_user_indexes;

-- Reindex (maintenance)
REINDEX DATABASE astrology_db;
```

---

## Monitoring & Troubleshooting

### Check Database Size

```sql
SELECT pg_size_pretty(pg_database_size('astrology_db'));
```

### Active Connections

```sql
SELECT * FROM pg_stat_activity WHERE datname = 'astrology_db';
```

### Long-Running Queries

```sql
SELECT pid, now() - pg_stat_statements.query_start AS duration, query
FROM pg_stat_statements
WHERE query NOT ILIKE '%pg_stat%'
ORDER BY duration DESC
LIMIT 10;
```

### Slow Queries Log

Enable in `postgresql.conf`:
```
log_min_duration_statement = 1000  # Log queries > 1 second
log_line_prefix = '%t [%p]: [%l-1] user=%u,db=%d,app=%a,client=%h '
```

---

## Development vs Production

### Development
```bash
export DATABASE_URL="postgresql://astrology:astrology_dev@localhost:5432/astrology_db"
export ENV="development"
```

### Production
```bash
export DATABASE_URL="postgresql://username:password@prod-host:5432/astrology_prod"
export ENV="production"
```

**Recommended:** Use environment-specific `.env` files

---

## Docker Setup (Alternative)

If using Docker Compose (see docker-compose.yml):

```bash
# Start PostgreSQL
docker-compose up -d postgres

# Wait for it to be ready
sleep 10

# Create database
docker-compose exec postgres psql -U astrology_dev -c "CREATE DATABASE astrology_db;"

# Enable extensions
docker-compose exec postgres psql -U astrology_dev -d astrology_db -c "CREATE EXTENSION \"uuid-ossp\"; CREATE EXTENSION \"pgcrypto\";"

# Run migrations
docker-compose exec backend alembic upgrade head
```

---

## Useful Commands

```bash
# Connect to database
psql -U astrology -d astrology_db -h localhost

# List all databases
\l

# List all tables
\dt

# Describe table
\d table_name

# Show indexes
\di

# Show constraints
\d table_name

# Quit
\q

# Import from file
psql -U astrology -d astrology_db < file.sql

# Export to file
pg_dump -U astrology astrology_db > export.sql
```

---

## Next Steps

1. ✅ Database schema created
2. ⏭️ Create Alembic migrations
3. ⏭️ SQLAlchemy models (DONE - models.py)
4. ⏭️ API endpoints (CRUD operations)
5. ⏭️ Seed data for testing
6. ⏭️ Database tests
