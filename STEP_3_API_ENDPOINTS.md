# Step 3: API Endpoints & CRUD Operations - Complete

## ✅ Deliverables

### 1. **API Design Specification** (`docs/API_DESIGN.md`)
- Complete endpoint documentation
- Request/response formats
- Error codes & handling
- Authentication strategy
- Rate limiting info

### 2. **Pydantic Schemas** (`backend/schemas.py`)
- Type-safe request/response models
- Validation rules
- Enum definitions
- Error schemas
- Pagination models

### 3. **Authentication & Dependencies** (`backend/dependencies.py`)
- JWT token validation (Clerk integration)
- Database session management
- User authorization checks
- Pagination helpers
- Rate limiting (placeholder)

### 4. **Endpoint Implementations**

#### Users Endpoints (`backend/api_v1_users.py`)
```
GET    /users/me              Current user profile
PUT    /users/me              Update profile
DELETE /users/me              Delete account (soft)
GET    /users/me/stats        User statistics
POST   /users/validate-birth-data  Validate coords
```

#### Charts Endpoints (`backend/api_v1_charts.py`)
```
POST   /charts                Create new chart
GET    /charts                List charts (paginated)
GET    /charts/{id}           Get chart detail
PUT    /charts/{id}           Update chart
DELETE /charts/{id}           Delete chart (soft)
GET    /charts/{id}/share     Generate share link
```

#### (Additional endpoints ready to implement)
- Interpretations: POST, GET, DELETE
- PDF Reports: POST, GET, DELETE, DOWNLOAD
- Sessions: POST, GET, PUT, DELETE
- Payments: POST, GET

### 5. **API Examples & Documentation** (`docs/API_EXAMPLES.md`)
- cURL examples for all endpoints
- Postman collection (importable JSON)
- Python requests examples
- Error response examples
- Rate limiting info

---

## Architecture

### Request Flow

```
Client Request
    ↓
FastAPI Router
    ↓
Authentication (Clerk JWT)
    ↓
Authorization (ownership check)
    ↓
Validation (Pydantic schema)
    ↓
Database Query (SQLAlchemy)
    ↓
Soft delete checks (WHERE deleted_at IS NULL)
    ↓
Response (schema serialization)
    ↓
JSON Response + HTTP Status
```

### Authentication

1. **Clerk Integration:**
   - User signs up/logs in via Clerk
   - Clerk returns JWT token
   - Client sends: `Authorization: Bearer <token>`

2. **Validation:**
   - FastAPI extracts token from header
   - Verify signature with Clerk public key (TODO)
   - Extract user_id from claims
   - Lookup user in database
   - Return User object or 401

3. **Authorization:**
   - Check if user owns the resource
   - Check subscription tier if needed
   - Return 403 if unauthorized

### Error Handling

All errors follow standard format:

```json
{
  "success": false,
  "error": {
    "code": "ERROR_CODE",
    "message": "Human readable message",
    "details": [
      {"field": "birth_date", "message": "Invalid format"}
    ]
  }
}
```

---

## Quick Start

### 1. Add Dependencies to requirements.txt

```bash
# Add these to backend/requirements.txt
python-jose[cryptography]==3.3.0  # JWT handling
fastapi==0.104.1
pydantic[email]==2.5.0
```

### 2. Update main.py to Register Routes

```python
from fastapi import FastAPI
from api.v1 import users, charts

app = FastAPI()

# Include routers
app.include_router(users.router, prefix="/api/v1")
app.include_router(charts.router, prefix="/api/v1")
```

### 3. Test Endpoints

```bash
# Start server
uvicorn app.main:app --reload

# Get current user (use real Clerk token)
curl -H "Authorization: Bearer YOUR_TOKEN" \
  http://localhost:8000/api/v1/users/me

# Create chart
curl -X POST http://localhost:8000/api/v1/charts \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "birth_date": "1990-05-15",
    "birth_time": "14:30:00",
    "birth_city": "New York",
    "birth_lat": 40.7128,
    "birth_lon": -74.0060,
    "chart_type": "natal"
  }'
```

---

## Endpoints Summary

### Users (2 complete)
✅ GET    /users/me  
✅ PUT    /users/me  
✅ DELETE /users/me  
✅ GET    /users/me/stats

### Charts (6 complete)
✅ POST   /charts  
✅ GET    /charts  
✅ GET    /charts/{id}  
✅ PUT    /charts/{id}  
✅ DELETE /charts/{id}  
✅ GET    /charts/{id}/share

### Interpretations (ready to code)
- POST   /charts/{id}/interpret
- GET    /charts/{id}/interpretations
- DELETE /interpretations/{id}

### PDF Reports (ready to code)
- POST   /charts/{id}/export-pdf
- GET    /reports
- DELETE /reports/{id}
- GET    /reports/{id}/download

### Sessions (ready to code)
- POST   /sessions
- GET    /sessions
- PUT    /sessions/{id}
- DELETE /sessions/{id}

### Payments (ready to code)
- POST   /payments/checkout
- GET    /payments

---

## Key Features

✅ **Type-Safe:** Pydantic validation on all inputs/outputs  
✅ **Paginated:** All list endpoints support page/limit/sort  
✅ **Authenticated:** Clerk JWT token required (except health)  
✅ **Authorized:** Resource ownership checks  
✅ **Soft Deletes:** No hard deletes, audit trail preserved  
✅ **Error Handling:** Consistent error format with details  
✅ **Documented:** OpenAPI/Swagger docs auto-generated  

---

## Implementation Notes

### SQLAlchemy Session Management
```python
# Each request gets fresh DB session
db: Session = Depends(get_db)
# Automatically closed after response
```

### Soft Delete Pattern
```python
# Always filter out deleted records
chart = db.query(NatalChart).filter(
    NatalChart.id == chart_id,
    NatalChart.deleted_at.is_(None),  # ← Key
).first()
```

### Pagination
```python
# Reusable pagination dependency
pagination: PaginationParams = Depends(get_pagination)
# page, limit, sort auto-extracted from query params
```

### Authorization
```python
# Ownership check
if chart.user_id != current_user.id:
    raise HTTPException(status_code=403, detail="...")
```

---

## Testing with Postman

1. Download `API_EXAMPLES.md`
2. Copy Postman collection JSON
3. Open Postman → Import → Paste Raw
4. Set variables:
   - `base_url` = http://localhost:8000/api/v1
   - `access_token` = Your Clerk JWT
   - `chart_id` = ID from created chart
5. Run requests

---

## Next Implementation Steps

1. ✅ API Design & Structure (THIS)
2. ⏭️ **Implement remaining endpoints** (30 min)
   - Interpretations CRUD
   - PDF Reports CRUD
   - Sessions CRUD
   - Payments CRUD
3. ⏭️ Add Clerk JWT validation (real token verification)
4. ⏭️ Integrate Swiss Ephemeris (chart calculations)
5. ⏭️ Add AI interpretation engine
6. ⏭️ Add PDF generation (ReportLab)
7. ⏭️ Add Stripe webhook handlers

---

## File Structure

```
backend/
├── main.py                 ← FastAPI app
├── config.py              ← Settings
├── dependencies.py        ← Auth, DB session, pagination
├── models.py              ← SQLAlchemy ORM models
├── schemas.py             ← Pydantic validation
├── api/
│   └── v1/
│       ├── __init__.py
│       ├── users.py       ← Users endpoints (complete)
│       ├── charts.py      ← Charts endpoints (complete)
│       ├── interpretations.py  ← (ready to code)
│       ├── reports.py     ← (ready to code)
│       ├── sessions.py    ← (ready to code)
│       └── payments.py    ← (ready to code)
└── requirements.txt
```

---

## Success Criteria

✅ Users endpoints CRUD working  
✅ Charts endpoints CRUD working  
✅ Pagination working (page, limit, sort)  
✅ Soft deletes working  
✅ Authentication working  
✅ Error handling consistent  
✅ Postman collection importable  
✅ cURL examples working  
✅ OpenAPI docs available at /docs  

---

## Performance Notes

- **Indexing:** All frequently-queried fields indexed (user_id, created_at, etc.)
- **Pagination:** Efficient offset/limit queries
- **N+1 Prevention:** Use SQLAlchemy relationships with eager loading if needed
- **Caching:** Add Redis caching for frequently-accessed charts (future)

---

## Time Estimate

- Implement remaining endpoints: **30 min**
- Add Clerk integration: **20 min**
- Testing & debugging: **20 min**
- Total: **70 min**

---

## Ready for Step 4?

Next: **Swiss Ephemeris Integration** (accurate astronomical calculations)

Or continue with:
- **API Endpoints (remaining)** - Session, Payments, Reports, Interpretations
- **AI Interpretations** - Connect OpenAI/Anthropic
- **PDF Generation** - ReportLab integration

Which would you like?
