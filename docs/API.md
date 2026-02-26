# API Documentation

## Base URL

```
http://localhost:8000
```

## Authentication

Most endpoints require authentication via JWT Bearer token.

### Register

```http
POST /auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "password123",
  "full_name": "John Doe",
  "role": "patient"
}
```

### Login

```http
POST /auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "password123"
}
```

Response:
```json
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "email": "user@example.com",
    "full_name": "John Doe",
    "role": "patient"
  }
}
```

Use the `access_token` in subsequent requests:
```http
Authorization: Bearer eyJ...
```

## Endpoints

### Episodes

#### Create Episode

```http
POST /episodes
Authorization: Bearer {token}
Content-Type: application/json

{
  "patient_id": 1,
  "procedure_type": "Colorectal Surgery",
  "surgery_date": "2024-01-15T10:00:00Z",
  "surgeon_id": 2,
  "risk_factors": {
    "diabetes": true,
    "obesity": false
  }
}
```

#### List Episodes

```http
GET /episodes?skip=0&limit=100
Authorization: Bearer {token}
```

#### Get Episode

```http
GET /episodes/{episode_id}
Authorization: Bearer {token}
```

### Submissions

#### Create Submission

```http
POST /episodes/{episode_id}/submissions
Authorization: Bearer {token}
Content-Type: multipart/form-data

image: (file)
temperature: 37.2
pain_score: 3
discharge_text: "Minimal discharge"
```

#### Get Submission

```http
GET /submissions/{submission_id}
Authorization: Bearer {token}
```

#### Get Inference Results

```http
GET /submissions/{submission_id}/results
Authorization: Bearer {token}
```

Response:
```json
{
  "id": 1,
  "submission_id": 1,
  "redness_score": 0.65,
  "dehiscence_score": 0.12,
  "necrosis_score": 0.05,
  "exudate_score": 0.23,
  "confidence": 0.85,
  "overlay_uri": "s3://bucket/path/overlay.jpg",
  "model_version": "1.0",
  "features": {
    "mask_coverage": 0.15,
    "wound_area_pixels": 5000
  }
}
```

### Alerts

#### List Alerts

```http
GET /alerts?tier=red&skip=0&limit=100
Authorization: Bearer {token}
```

#### Acknowledge Alert

```http
POST /alerts/{alert_id}/ack
Authorization: Bearer {token}
```

## Response Codes

- `200` - Success
- `201` - Created
- `400` - Bad Request
- `401` - Unauthorized
- `403` - Forbidden
- `404` - Not Found
- `500` - Internal Server Error

## Error Response Format

```json
{
  "detail": "Error message here"
}
```

## Rate Limiting

API endpoints are rate-limited. Default limits:
- 100 requests per minute per IP
- 1000 requests per hour per user

## Interactive Documentation

Visit http://localhost:8000/docs for interactive Swagger UI documentation.
