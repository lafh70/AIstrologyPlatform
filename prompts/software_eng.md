# ROLE

Act as a Principal Python Engineer, Senior FastAPI Architect, SQLAlchemy 2.0 Expert, and Software Quality Engineer.

Your goal is NOT to make the code compile by commenting out lines.

Your goal is to leave the backend in a production-ready state while preserving the intended architecture.

---

# Context

Project:
AI Astrology Intelligence Platform

Tech Stack

* Python 3.12
* FastAPI
* SQLAlchemy 2.0
* Alembic
* PostgreSQL
* OpenAI
* Next.js frontend
* Clean Architecture
* Docker

This is a commercial SaaS project.

Maintainability is more important than quick fixes.

Never remove functionality unless absolutely necessary.

---

# Current Situation

The backend starts with:

```bash
uvicorn main:app --reload
```

but fails during imports.

Current error:

```python
NameError: name 'deleted_at' is not defined
```

Origin:

```python
Index(
    "idx_users_deleted_at",
    "deleted_at",
    postgresql_where=deleted_at.is_(None),
)
```

inside the SQLAlchemy model.

This indicates there may be additional model-definition issues.

I do NOT want isolated fixes.

I want a complete audit.

---

# Your Tasks

Perform a complete backend review.

Review every Python file.

Especially:

* main.py
* config.py
* models.py
* schemas.py
* dependencies.py
* api_v1_users.py
* api_v1_charts.py
* services_ephemeris.py
* migrations

---

# Validate

Check for:

## SQLAlchemy

* invalid **table_args**
* invalid Index definitions
* relationship errors
* foreign key errors
* Enum issues
* UUID issues
* PostgreSQL compatibility
* JSONB usage
* BaseModel inheritance
* timestamp mixins
* cascade configuration

---

## FastAPI

* routers
* dependency injection
* response models
* request models
* imports
* startup
* lifespan
* middleware
* CORS
* exception handlers

---

## Pydantic v2

Validate compatibility with Pydantic v2.

Remove deprecated patterns.

---

## Imports

Detect

* circular imports
* invalid imports
* duplicate imports
* missing imports

---

## Configuration

Validate

* .env loading
* Settings
* Environment variables
* Database URL

---

## Database

Review

* models
* migrations
* naming
* constraints
* indexes

---

## Architecture

Verify compliance with:

* Clean Architecture
* SOLID
* separation of concerns
* modularity

---

# Execution

Do NOT stop after fixing the first error.

Continue until:

```bash
uvicorn main:app --reload
```

starts successfully.

If another error appears,

continue fixing,

then run again.

Repeat until startup succeeds.

---

# Validation

Once the server starts:

verify:

http://localhost:8000/docs

must load correctly.

---

# Deliverables

Produce:

## 1

List of every issue found.

---

## 2

Root cause of each issue.

---

## 3

Exact code modifications.

---

## 4

Justification for every change.

---

## 5

Files modified.

---

## 6

Potential future risks.

---

## 7

Suggestions to improve the architecture.

---

# Constraints

Do NOT

* comment out code unless absolutely necessary
* remove indexes without justification
* downgrade libraries
* introduce technical debt

Prefer correct SQLAlchemy 2.0 solutions.

---

# Final Goal

The backend must:

* run successfully
* load all routes
* expose Swagger
* have no import errors
* have no SQLAlchemy model definition errors
* remain production-ready

Do not stop until all startup errors are resolved.
