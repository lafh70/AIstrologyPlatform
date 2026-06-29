# API Design - AI Astrology Intelligence Platform

## Overview

**Base URL:** `http://localhost:8000/api/v1`  
**Authentication:** Clerk JWT tokens (Authorization: Bearer token)  
**Response Format:** JSON  
**Error Format:** Standard HTTP status codes + error details  

---

## API Endpoints

### Authentication & Users

```
POST   /auth/register              Create account
POST   /auth/login                 Login (Clerk)
GET    /users/me                   Current user profile
PUT    /users/me                   Update profile
GET    /users/{id}                 Get user by ID
DELETE /users/{id}                 Delete account (soft)
```

### Natal Charts

```
POST   /charts/create              Create new chart
GET    /charts                     List user's charts (paginated)
GET    /charts/{id}                Get chart detail
PUT    /charts/{id}                Update chart
DELETE /charts/{id}                Delete chart (soft)
GET    /charts/{id}/share          Get share link
```

### Interpretations

```
POST   /charts/{id}/interpret      Generate AI interpretation
GET    /charts/{id}/interpretations List interpretations for chart
GET    /interpretations/{id}       Get specific interpretation
DELETE /interpretations/{id}       Delete interpretation
```

### PDF Reports

```
POST   /charts/{id}/export-pdf     Generate PDF report
GET    /reports                    List user's PDFs
GET    /reports/{id}               Get PDF metadata
DELETE /reports/{id}               Delete PDF
GET    /reports/{id}/download      Download PDF file
```

### Professional Sessions

```
POST   /sessions                   Create session (astrologer)
GET    /sessions                   List sessions
GET    /sessions/{id}              Get session detail
PUT    /sessions/{id}              Update session
DELETE /sessions/{id}              Cancel session
GET    /sessions/{id}/clients      List session clients
```

### Payments

```
POST   /payments/checkout          Create Stripe session
GET    /payments                   List user's payments
GET    /payments/{id}              Get payment detail
```

### Admin / System

```
GET    /health                     Health check
GET    /metrics                    System metrics (auth required)
```

---

## Request/Response Formats

### Standard Response (Success)

```json
{
  "success": true,
  "data": { /* actual data */ },
  "meta": {
    "timestamp": "2026-06-28T22:30:00Z",
    "request_id": "req_abc123def456"
  }
}
```

### Standard Response (Error)

```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid birth date format",
    "details": [
      {
        "field": "birth_date",
        "message": "Date must be YYYY-MM-DD"
      }
    ]
  },
  "meta": {
    "timestamp": "2026-06-28T22:30:00Z",
    "request_id": "req_abc123def456"
  }
}
```

### Paginated Response

```json
{
  "success": true,
  "data": [ /* array of items */ ],
  "pagination": {
    "page": 1,
    "limit": 20,
    "total": 150,
    "pages": 8
  }
}
```

---

## Endpoint Details

### Users Endpoints

#### POST /auth/register
Create new account

**Request:**
```json
{
  "email": "user@example.com",
  "name": "John Doe",
  "password": "secure_password"
}
```

**Response:** 201 Created
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "user@example.com",
  "name": "John Doe",
  "subscription_tier": "free",
  "created_at": "2026-06-28T22:30:00Z"
}
```

#### GET /users/me
Get current user profile

**Headers:**
```
Authorization: Bearer eyJhbGc...
```

**Response:** 200 OK
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "user@example.com",
  "name": "John Doe",
  "birth_date": "1990-05-15",
  "birth_time": "14:30:00",
  "birth_city": "New York",
  "birth_lat": 40.7128,
  "birth_lon": -74.0060,
  "subscription_tier": "free",
  "trial_ends_at": null,
  "created_at": "2026-06-28T22:30:00Z",
  "updated_at": "2026-06-28T22:30:00Z"
}
```

#### PUT /users/me
Update profile

**Request:**
```json
{
  "name": "Jane Doe",
  "birth_date": "1990-05-15",
  "birth_time": "14:30:00",
  "birth_city": "New York",
  "birth_lat": 40.7128,
  "birth_lon": -74.0060
}
```

**Response:** 200 OK

#### DELETE /users/{id}
Soft delete account

**Response:** 204 No Content

---

### Charts Endpoints

#### POST /charts/create
Calculate new natal chart

**Request:**
```json
{
  "birth_date": "1990-05-15",
  "birth_time": "14:30:00",
  "birth_city": "New York",
  "birth_lat": 40.7128,
  "birth_lon": -74.0060,
  "chart_type": "natal",
  "chart_title": "My Birth Chart"
}
```

**Response:** 201 Created
```json
{
  "id": "660e8400-e29b-41d4-a716-446655440000",
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "chart_type": "natal",
  "calculated_at": "2026-06-28T22:30:00Z",
  "planet_data": {
    "sun": {"lon": 23.45, "lat": 0.0, "speed": 1.017},
    "moon": {"lon": 156.78, "lat": 5.15, "speed": 13.226},
    "mercury": {"lon": 25.67, "lat": -1.23, "speed": 1.234},
    "venus": {"lon": 18.90, "lat": 3.45, "speed": 1.198},
    "mars": {"lon": 298.56, "lat": 1.86, "speed": 0.524},
    "jupiter": {"lon": 123.45, "lat": 0.12, "speed": 0.098},
    "saturn": {"lon": 45.67, "lat": -2.34, "speed": 0.034}
  },
  "houses": {
    "house_1": {"lon": 12.34, "cusp": 12.34},
    "house_2": {"lon": 45.67, "cusp": 45.67},
    "house_3": {"lon": 78.90, "cusp": 78.90}
  },
  "aspects": {
    "sun_moon": {"angle": 90, "orb": 2.5, "type": "square"},
    "sun_mercury": {"angle": 2, "orb": 1.2, "type": "conjunction"},
    "venus_mars": {"angle": 180, "orb": 3.1, "type": "opposition"}
  },
  "is_public": false,
  "created_at": "2026-06-28T22:30:00Z"
}
```

#### GET /charts
List user's charts (paginated)

**Query Parameters:**
```
?page=1&limit=20&sort=-created_at&chart_type=natal
```

**Response:** 200 OK
```json
{
  "data": [ /* array of charts */ ],
  "pagination": {
    "page": 1,
    "limit": 20,
    "total": 5,
    "pages": 1
  }
}
```

#### GET /charts/{id}
Get chart detail with all data

**Response:** 200 OK (full chart object)

#### PUT /charts/{id}
Update chart metadata (not ephemeris data)

**Request:**
```json
{
  "chart_title": "New Title",
  "is_public": true
}
```

**Response:** 200 OK

#### DELETE /charts/{id}
Soft delete chart

**Response:** 204 No Content

---

### Interpretations Endpoints

#### POST /charts/{id}/interpret
Generate AI interpretation

**Request:**
```json
{
  "ai_provider": "openai",
  "model_version": "gpt-4"
}
```

**Response:** 201 Created
```json
{
  "id": "770e8400-e29b-41d4-a716-446655440000",
  "chart_id": "660e8400-e29b-41d4-a716-446655440000",
  "interpretation_text": "Your natal chart reveals a dynamic personality...",
  "ai_provider": "openai",
  "model_version": "gpt-4",
  "tokens_used": 1234,
  "created_at": "2026-06-28T22:30:00Z"
}
```

#### GET /charts/{id}/interpretations
List all interpretations for chart

**Response:** 200 OK
```json
{
  "data": [ /* array of interpretations */ ]
}
```

---

### PDF Reports Endpoints

#### POST /charts/{id}/export-pdf
Generate PDF report

**Request:**
```json
{
  "include_aspects": true,
  "include_interpretation": true,
  "format": "a4"
}
```

**Response:** 201 Created
```json
{
  "id": "880e8400-e29b-41d4-a716-446655440000",
  "chart_id": "660e8400-e29b-41d4-a716-446655440000",
  "file_path": "pdfs/550e8400/660e8400.pdf",
  "file_size": 245632,
  "is_public": false,
  "download_count": 0,
  "created_at": "2026-06-28T22:30:00Z",
  "download_url": "https://supabase.../pdfs/550e8400/660e8400.pdf?token=xxx"
}
```

#### GET /reports/{id}/download
Download PDF file

**Response:** 302 Redirect (or 200 with file content)

---

### Sessions Endpoints

#### POST /sessions
Create appointment

**Request:**
```json
{
  "client_email": "client@example.com",
  "client_name": "Jane Client",
  "scheduled_at": "2026-07-15T14:00:00Z",
  "duration_minutes": 60,
  "notes": "First consultation"
}
```

**Response:** 201 Created
```json
{
  "id": "990e8400-e29b-41d4-a716-446655440000",
  "astrologer_id": "550e8400-e29b-41d4-a716-446655440000",
  "client_email": "client@example.com",
  "client_name": "Jane Client",
  "scheduled_at": "2026-07-15T14:00:00Z",
  "duration_minutes": 60,
  "status": "scheduled",
  "notes": "First consultation",
  "created_at": "2026-06-28T22:30:00Z"
}
```

#### GET /sessions
List astrologer's sessions

**Query Parameters:**
```
?status=scheduled&from_date=2026-07-01&to_date=2026-07-31
```

**Response:** 200 OK (paginated list)

#### PUT /sessions/{id}
Update session

**Request:**
```json
{
  "status": "completed",
  "notes": "Session went well, client interested in follow-up"
}
```

**Response:** 200 OK

---

### Payments Endpoints

#### POST /payments/checkout
Create Stripe checkout session

**Request:**
```json
{
  "tier": "pro",
  "billing_period": "monthly"
}
```

**Response:** 201 Created
```json
{
  "id": "aat0e8400-e29b-41d4-a716-446655440000",
  "session_id": "cs_test_xxx",
  "checkout_url": "https://checkout.stripe.com/pay/cs_test_xxx",
  "amount_cents": 999,
  "currency": "usd",
  "status": "pending"
}
```

#### GET /payments
List user's payments

**Response:** 200 OK (paginated list)

---

## Error Codes

| Code | HTTP | Description |
|------|------|-------------|
| `VALIDATION_ERROR` | 400 | Input validation failed |
| `UNAUTHORIZED` | 401 | Missing/invalid token |
| `FORBIDDEN` | 403 | Insufficient permissions |
| `NOT_FOUND` | 404 | Resource not found |
| `CONFLICT` | 409 | Resource conflict (e.g., duplicate email) |
| `RATE_LIMIT_EXCEEDED` | 429 | Too many requests |
| `INTERNAL_ERROR` | 500 | Server error |
| `SERVICE_UNAVAILABLE` | 503 | Dependency unavailable |

---

## Authentication

All endpoints (except /auth/*) require Clerk JWT token:

```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

Token validation:
1. Extract token from Authorization header
2. Verify signature with Clerk public key
3. Check expiration
4. Extract user_id from claims

---

## Rate Limiting

```
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 999
X-RateLimit-Reset: 1719595800
```

Limits:
- Anonymous: 100 req/hour
- Authenticated: 1000 req/hour
- Pro tier: 10,000 req/hour

---

## Pagination

```
GET /charts?page=1&limit=20&sort=-created_at
```

**Query Parameters:**
- `page`: 1-indexed (default: 1)
- `limit`: 1-100 (default: 20)
- `sort`: field (- for desc, no - for asc)

---

## Next Steps

✅ API Design Spec (THIS)  
⏭️ Implement Pydantic schemas  
⏭️ Implement endpoint handlers  
⏭️ Add error handling  
⏭️ Add authentication  
⏭️ Test with Postman/curl  
