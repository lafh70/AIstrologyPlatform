# API Examples & Usage

## Base URL

```
http://localhost:8000/api/v1
```

## Authentication

All endpoints (except health) require Bearer token:

```bash
curl -H "Authorization: Bearer YOUR_CLERK_JWT_TOKEN" \
  http://localhost:8000/api/v1/users/me
```

## User Endpoints

### Get Current User Profile

```bash
curl -X GET http://localhost:8000/api/v1/users/me \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Response:**
```json
{
  "success": true,
  "data": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "email": "user@example.com",
    "name": "John Doe",
    "birth_date": "1990-05-15",
    "birth_time": "14:30:00",
    "birth_city": "New York",
    "birth_lat": 40.7128,
    "birth_lon": -74.0060,
    "subscription_tier": "free",
    "created_at": "2026-06-28T22:30:00Z",
    "updated_at": "2026-06-28T22:30:00Z"
  }
}
```

### Update User Profile

```bash
curl -X PUT http://localhost:8000/api/v1/users/me \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Jane Doe",
    "birth_date": "1990-05-15",
    "birth_time": "14:30:00",
    "birth_city": "New York",
    "birth_lat": 40.7128,
    "birth_lon": -74.0060
  }'
```

### Get User Stats

```bash
curl -X GET http://localhost:8000/api/v1/users/me/stats \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Response:**
```json
{
  "success": true,
  "data": {
    "charts": 5,
    "interpretations": 15,
    "sessions": 3,
    "payments": 2,
    "subscription_tier": "pro",
    "trial_ends_at": null
  }
}
```

---

## Chart Endpoints

### Create Natal Chart

```bash
curl -X POST http://localhost:8000/api/v1/charts \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "birth_date": "1990-05-15",
    "birth_time": "14:30:00",
    "birth_city": "New York",
    "birth_lat": 40.7128,
    "birth_lon": -74.0060,
    "chart_type": "natal",
    "chart_title": "My Birth Chart"
  }'
```

**Response:** 201 Created
```json
{
  "success": true,
  "data": {
    "id": "660e8400-e29b-41d4-a716-446655440000",
    "user_id": "550e8400-e29b-41d4-a716-446655440000",
    "chart_type": "natal",
    "calculated_at": "2026-06-28T22:30:00Z",
    "planet_data": {
      "sun": {"lon": 23.45, "lat": 0.0, "speed": 1.017},
      "moon": {"lon": 156.78, "lat": 5.15, "speed": 13.226}
    },
    "houses": {...},
    "aspects": {...},
    "is_public": false,
    "chart_title": "My Birth Chart",
    "created_at": "2026-06-28T22:30:00Z",
    "updated_at": "2026-06-28T22:30:00Z"
  }
}
```

### List User's Charts

```bash
# Basic
curl -X GET http://localhost:8000/api/v1/charts \
  -H "Authorization: Bearer YOUR_TOKEN"

# With pagination and sorting
curl -X GET "http://localhost:8000/api/v1/charts?page=1&limit=20&sort=-created_at" \
  -H "Authorization: Bearer YOUR_TOKEN"

# Filter by chart type
curl -X GET "http://localhost:8000/api/v1/charts?chart_type=natal" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Response:**
```json
{
  "success": true,
  "data": [
    {/* chart 1 */},
    {/* chart 2 */}
  ],
  "pagination": {
    "page": 1,
    "limit": 20,
    "total": 5,
    "pages": 1
  }
}
```

### Get Chart Detail

```bash
curl -X GET http://localhost:8000/api/v1/charts/660e8400-e29b-41d4-a716-446655440000 \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Update Chart

```bash
curl -X PUT http://localhost:8000/api/v1/charts/660e8400-e29b-41d4-a716-446655440000 \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "chart_title": "Updated Title",
    "is_public": true
  }'
```

### Delete Chart

```bash
curl -X DELETE http://localhost:8000/api/v1/charts/660e8400-e29b-41d4-a716-446655440000 \
  -H "Authorization: Bearer YOUR_TOKEN"

# Response: 204 No Content
```

### Share Chart

```bash
curl -X GET http://localhost:8000/api/v1/charts/660e8400-e29b-41d4-a716-446655440000/share \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Response:**
```json
{
  "success": true,
  "data": {
    "share_url": "https://example.com/share/chart/660e8400-e29b-41d4-a716-446655440000",
    "is_public": true,
    "can_copy": true
  }
}
```

---

## Error Responses

### Validation Error (400)

```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request validation failed",
    "details": [
      {
        "field": "birth_date",
        "message": "Birth date cannot be in the future"
      }
    ]
  }
}
```

### Unauthorized (401)

```json
{
  "success": false,
  "error": {
    "code": "UNAUTHORIZED",
    "message": "Missing or invalid authentication token"
  }
}
```

### Forbidden (403)

```json
{
  "success": false,
  "error": {
    "code": "FORBIDDEN",
    "message": "You do not have access to this resource"
  }
}
```

### Not Found (404)

```json
{
  "success": false,
  "error": {
    "code": "NOT_FOUND",
    "message": "Chart not found"
  }
}
```

---

## Postman Collection

### Import Instructions

1. Open Postman
2. Click "Import"
3. Select "Paste Raw Text"
4. Copy/paste the collection JSON below
5. Click "Import"

### Collection JSON

```json
{
  "info": {
    "name": "AI Astrology API",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "item": [
    {
      "name": "Users",
      "item": [
        {
          "name": "Get Current User",
          "request": {
            "method": "GET",
            "header": [
              {
                "key": "Authorization",
                "value": "Bearer {{access_token}}",
                "type": "text"
              }
            ],
            "url": {
              "raw": "{{base_url}}/users/me",
              "host": ["{{base_url}}"],
              "path": ["users", "me"]
            }
          }
        },
        {
          "name": "Update Current User",
          "request": {
            "method": "PUT",
            "header": [
              {
                "key": "Authorization",
                "value": "Bearer {{access_token}}",
                "type": "text"
              }
            ],
            "body": {
              "mode": "raw",
              "raw": "{\n  \"name\": \"Jane Doe\",\n  \"birth_date\": \"1990-05-15\",\n  \"birth_time\": \"14:30:00\",\n  \"birth_city\": \"New York\",\n  \"birth_lat\": 40.7128,\n  \"birth_lon\": -74.0060\n}"
            },
            "url": {
              "raw": "{{base_url}}/users/me",
              "host": ["{{base_url}}"],
              "path": ["users", "me"]
            }
          }
        }
      ]
    },
    {
      "name": "Charts",
      "item": [
        {
          "name": "Create Chart",
          "request": {
            "method": "POST",
            "header": [
              {
                "key": "Authorization",
                "value": "Bearer {{access_token}}",
                "type": "text"
              }
            ],
            "body": {
              "mode": "raw",
              "raw": "{\n  \"birth_date\": \"1990-05-15\",\n  \"birth_time\": \"14:30:00\",\n  \"birth_city\": \"New York\",\n  \"birth_lat\": 40.7128,\n  \"birth_lon\": -74.0060,\n  \"chart_type\": \"natal\",\n  \"chart_title\": \"My Birth Chart\"\n}"
            },
            "url": {
              "raw": "{{base_url}}/charts",
              "host": ["{{base_url}}"],
              "path": ["charts"]
            }
          }
        },
        {
          "name": "List Charts",
          "request": {
            "method": "GET",
            "header": [
              {
                "key": "Authorization",
                "value": "Bearer {{access_token}}",
                "type": "text"
              }
            ],
            "url": {
              "raw": "{{base_url}}/charts?page=1&limit=20&sort=-created_at",
              "host": ["{{base_url}}"],
              "path": ["charts"],
              "query": [
                {"key": "page", "value": "1"},
                {"key": "limit", "value": "20"},
                {"key": "sort", "value": "-created_at"}
              ]
            }
          }
        },
        {
          "name": "Get Chart",
          "request": {
            "method": "GET",
            "header": [
              {
                "key": "Authorization",
                "value": "Bearer {{access_token}}",
                "type": "text"
              }
            ],
            "url": {
              "raw": "{{base_url}}/charts/{{chart_id}}",
              "host": ["{{base_url}}"],
              "path": ["charts", "{{chart_id}}"]
            }
          }
        },
        {
          "name": "Delete Chart",
          "request": {
            "method": "DELETE",
            "header": [
              {
                "key": "Authorization",
                "value": "Bearer {{access_token}}",
                "type": "text"
              }
            ],
            "url": {
              "raw": "{{base_url}}/charts/{{chart_id}}",
              "host": ["{{base_url}}"],
              "path": ["charts", "{{chart_id}}"]
            }
          }
        }
      ]
    }
  ],
  "variable": [
    {
      "key": "base_url",
      "value": "http://localhost:8000/api/v1"
    },
    {
      "key": "access_token",
      "value": "YOUR_CLERK_JWT_TOKEN"
    },
    {
      "key": "chart_id",
      "value": "660e8400-e29b-41d4-a716-446655440000"
    }
  ]
}
```

---

## Testing with Python Requests

```python
import requests

BASE_URL = "http://localhost:8000/api/v1"
TOKEN = "YOUR_CLERK_JWT_TOKEN"

headers = {"Authorization": f"Bearer {TOKEN}"}

# Get current user
response = requests.get(f"{BASE_URL}/users/me", headers=headers)
user = response.json()["data"]
print(user)

# Create chart
chart_data = {
    "birth_date": "1990-05-15",
    "birth_time": "14:30:00",
    "birth_city": "New York",
    "birth_lat": 40.7128,
    "birth_lon": -74.0060,
    "chart_type": "natal",
    "chart_title": "My Birth Chart"
}
response = requests.post(f"{BASE_URL}/charts", json=chart_data, headers=headers)
chart = response.json()["data"]
print(chart)

# List charts
response = requests.get(f"{BASE_URL}/charts?page=1&limit=20", headers=headers)
charts = response.json()["data"]
print(charts)
```

---

## Health Check

```bash
curl http://localhost:8000/health
```

**Response:**
```json
{
  "status": "ok",
  "environment": "development",
  "app": "AI Astrology Intelligence Platform"
}
```

---

## Rate Limiting

Check response headers for rate limit info:

```bash
curl -i http://localhost:8000/api/v1/charts \
  -H "Authorization: Bearer YOUR_TOKEN"
```

Response headers:
```
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 999
X-RateLimit-Reset: 1719595800
```
