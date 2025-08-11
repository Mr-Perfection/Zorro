# Zorro Daily API Documentation

## Overview

The Zorro Daily API provides endpoints for AI-powered stock analysis, report generation, and user management. The API uses PostgreSQL as both the database and task queue, with long-running tasks processed by ECS workers in production.

**Base URL**: 
- Development: `http://localhost:8000/api/v1`
- Production: `https://api.zorrohq.com/api/v1`

**Authentication**: Supabase JWT tokens in Authorization header

---

## Authentication

All endpoints except health checks require authentication via Supabase JWT tokens.

```bash
curl -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  https://api.zorrohq.com/api/v1/user/subscription
```

### Getting a Token

Tokens are obtained through Supabase Auth after user login:

```javascript
const { data: { session } } = await supabase.auth.getSession()
const token = session?.access_token
```

---

## Core Endpoints

### Reports

#### Generate Report (Async)

Submits a report generation task for processing. Returns immediately with a task ID.

**POST** `/api/v1/reports/generate`

```json
// Request
{
  "symbol": "NVDA"
}

// Response (Report exists)
{
  "status": "exists",
  "report_id": "550e8400-e29b-41d4-a716-446655440000",
  "message": "Report already exists for today"
}

// Response (New task)
{
  "status": "queued",
  "task_id": "123e4567-e89b-12d3-a456-426614174000",
  "message": "Report generation started",
  "estimated_time_minutes": 30
}
```

**Processing Time**: 5-30 minutes depending on API availability

#### Get Report

Retrieves a generated report by ID.

**GET** `/api/v1/reports/{report_id}`

```json
// Response
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "symbol": "NVDA",
  "date": "2024-12-20",
  "recommendation": "BUY",
  "confidence_score": 87,
  "content": {
    "executive_summary": "...",
    "fundamental_analysis": "...",
    "technical_analysis": "...",
    "sentiment_analysis": "...",
    "risk_assessment": "...",
    "key_factors": [
      "AI chip demand surge",
      "Strong datacenter growth",
      "Technical breakout"
    ],
    "entry_points": [485.00, 480.00],
    "exit_points": [520.00, 475.00],
    "stop_loss": 470.00
  },
  "generated_at": "2024-12-20T10:00:00Z"
}
```

#### List Reports

Get all reports for the authenticated user.

**GET** `/api/v1/reports`

Query Parameters:
- `symbol` (optional): Filter by stock symbol
- `start_date` (optional): Start date (YYYY-MM-DD)
- `end_date` (optional): End date (YYYY-MM-DD)
- `limit` (default: 10, max: 100)
- `offset` (default: 0)

```json
// Response
{
  "reports": [
    {
      "id": "...",
      "symbol": "NVDA",
      "date": "2024-12-20",
      "recommendation": "BUY",
      "confidence_score": 87
    }
  ],
  "total": 45,
  "limit": 10,
  "offset": 0
}
```

#### Get Needed Reports

Returns list of unique symbols that need report generation (used by cron job).

**GET** `/api/v1/reports/needed`

```json
// Response
{
  "symbols": ["NVDA", "AAPL", "TSLA", "MSFT"],
  "count": 4,
  "date": "2024-12-20"
}
```

---

### Tasks

#### Get Task Status

Check the status of a long-running task.

**GET** `/api/v1/tasks/{task_id}`

```json
// Response (Pending)
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "type": "report_generation",
  "status": "pending",
  "created_at": "2024-12-20T10:00:00Z",
  "position_in_queue": 3
}

// Response (Processing)
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "type": "report_generation",
  "status": "processing",
  "started_at": "2024-12-20T10:05:00Z",
  "created_at": "2024-12-20T10:00:00Z"
}

// Response (Completed)
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "type": "report_generation", 
  "status": "completed",
  "result": {
    "report_id": "550e8400-e29b-41d4-a716-446655440000",
    "symbol": "NVDA"
  },
  "started_at": "2024-12-20T10:05:00Z",
  "completed_at": "2024-12-20T10:25:00Z",
  "created_at": "2024-12-20T10:00:00Z",
  "provider_used": "openai"
}

// Response (Failed)
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "type": "report_generation",
  "status": "failed",
  "error": "All LLM providers failed after 3 retries",
  "started_at": "2024-12-20T10:05:00Z",
  "completed_at": "2024-12-20T10:50:00Z",
  "created_at": "2024-12-20T10:00:00Z"
}
```

**Status Values**:
- `pending`: Task is queued
- `processing`: Task is being processed
- `completed`: Task finished successfully
- `failed`: Task failed after retries

#### Cancel Task

Cancel a pending or processing task.

**DELETE** `/api/v1/tasks/{task_id}`

```json
// Response
{
  "status": "cancelled",
  "message": "Task cancelled successfully"
}
```

---

### User Management

#### Get User Subscription

Get the current user's subscription details.

**GET** `/api/v1/user/subscription`

```json
// Response
{
  "id": "789e0123-e89b-12d3-a456-426614174000",
  "user_id": "user_123",
  "stock_symbol": "NVDA",
  "is_paused": false,
  "email_enabled": true,
  "persona_type": "ambitious_professional",
  "created_at": "2024-12-01T08:00:00Z",
  "updated_at": "2024-12-15T10:30:00Z"
}
```

#### Update Stock Symbol

Change the stock symbol the user is tracking.

**PUT** `/api/v1/user/stock`

```json
// Request
{
  "symbol": "AAPL"
}

// Response
{
  "status": "success",
  "message": "Stock symbol updated",
  "previous_symbol": "NVDA",
  "new_symbol": "AAPL"
}
```

#### Update Persona

Update the user's persona type for personalization.

**PUT** `/api/v1/user/persona`

```json
// Request
{
  "persona_type": "experienced_investor"
}

// Response
{
  "status": "success",
  "message": "Persona updated",
  "persona_type": "experienced_investor"
}
```

**Valid Persona Types**:
- `overwhelmed_beginner`
- `cautious_saver`
- `experienced_investor`
- `ambitious_professional`

---

### Stock Validation

#### Validate Stock Symbol

Check if a stock symbol is valid and tradeable.

**POST** `/api/v1/stocks/validate`

```json
// Request
{
  "symbol": "NVDA"
}

// Response (Valid)
{
  "valid": true,
  "symbol": "NVDA",
  "company_name": "NVIDIA Corporation",
  "exchange": "NASDAQ",
  "market_cap": "1.2T",
  "sector": "Technology"
}

// Response (Invalid)
{
  "valid": false,
  "symbol": "INVALID",
  "error": "Symbol not found"
}
```

#### Get Popular Stocks

Get a list of popular stocks for quick selection.

**GET** `/api/v1/stocks/popular`

```json
// Response
{
  "stocks": [
    {
      "symbol": "NVDA",
      "company_name": "NVIDIA Corporation",
      "popularity_rank": 1,
      "subscriber_count": 450
    },
    {
      "symbol": "AAPL",
      "company_name": "Apple Inc.",
      "popularity_rank": 2,
      "subscriber_count": 380
    },
    {
      "symbol": "TSLA",
      "company_name": "Tesla, Inc.",
      "popularity_rank": 3,
      "subscriber_count": 320
    }
  ]
}
```

---

### Email Service

#### Send Daily Reports (Cron Endpoint)

Triggers daily email send to all active subscribers. Protected by API key.

**POST** `/api/v1/email/send-daily`

Headers:
```
X-API-Key: YOUR_CRON_API_KEY
```

```json
// Request (optional filters)
{
  "test_mode": false,
  "limit": null
}

// Response
{
  "status": "success",
  "emails_queued": 1250,
  "estimated_completion_minutes": 15,
  "task_id": "email-batch-2024-12-20"
}
```

#### Get Email Status

Check email delivery status for a user.

**GET** `/api/v1/user/email-status`

```json
// Response
{
  "email_enabled": true,
  "last_sent": "2024-12-20T08:00:00Z",
  "last_opened": "2024-12-20T08:15:00Z",
  "delivery_time": "08:00 EST",
  "frequency": "weekdays",
  "total_sent": 15,
  "total_opened": 12
}
```

---

## Error Handling

### Error Response Format

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid stock symbol",
    "details": {
      "field": "symbol",
      "value": "INVALID123"
    }
  },
  "request_id": "req_123abc"
}
```

### Common Error Codes

| Code | HTTP Status | Description |
|------|------------|-------------|
| `VALIDATION_ERROR` | 400 | Invalid request parameters |
| `UNAUTHORIZED` | 401 | Missing or invalid JWT token |
| `FORBIDDEN` | 403 | Insufficient permissions |
| `NOT_FOUND` | 404 | Resource not found |
| `CONFLICT` | 409 | Resource already exists |
| `RATE_LIMITED` | 429 | Too many requests |
| `PROVIDER_ERROR` | 502 | LLM provider failure |
| `TIMEOUT` | 504 | Request timeout |
| `INTERNAL_ERROR` | 500 | Server error |

---

## Rate Limiting

API rate limits per user:

| Endpoint Type | Limit | Window |
|--------------|-------|---------|
| Report Generation | 5 | Per hour |
| Read Operations | 100 | Per minute |
| Write Operations | 20 | Per minute |

Rate limit headers:
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1703080800
```

---

## Webhooks

Configure webhooks to receive notifications when tasks complete.

### Register Webhook

**POST** `/api/v1/webhooks`

```json
// Request
{
  "url": "https://your-app.com/webhook",
  "events": ["report.completed", "report.failed"],
  "secret": "your_webhook_secret"
}

// Response
{
  "id": "webhook_123",
  "url": "https://your-app.com/webhook",
  "events": ["report.completed", "report.failed"],
  "created_at": "2024-12-20T10:00:00Z"
}
```

### Webhook Payload

```json
{
  "event": "report.completed",
  "timestamp": "2024-12-20T10:25:00Z",
  "data": {
    "task_id": "123e4567-e89b-12d3-a456-426614174000",
    "report_id": "550e8400-e29b-41d4-a716-446655440000",
    "symbol": "NVDA",
    "user_id": "user_123"
  }
}
```

Webhook signature verification:
```python
import hmac
import hashlib

def verify_webhook(payload, signature, secret):
    expected = hmac.new(
        secret.encode(),
        payload.encode(),
        hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(expected, signature)
```

---

## Testing

### Health Check

**GET** `/api/v1/health`

```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2024-12-20T10:00:00Z",
  "services": {
    "database": "healthy",
    "openai": "healthy",
    "anthropic": "healthy",
    "email": "healthy"
  }
}
```

### Test Endpoints (Development Only)

```bash
# Generate test report
curl -X POST http://localhost:8000/api/v1/test/generate-report \
  -H "Content-Type: application/json" \
  -d '{"symbol": "NVDA", "mock": true}'

# Simulate task processing
curl -X POST http://localhost:8000/api/v1/test/process-tasks
```

---

## SDK Examples

### Python

```python
import httpx
from datetime import datetime

class ZorroAPI:
    def __init__(self, token: str, base_url: str = "https://api.zorrohq.com"):
        self.client = httpx.AsyncClient(
            base_url=base_url,
            headers={"Authorization": f"Bearer {token}"}
        )
    
    async def generate_report(self, symbol: str) -> dict:
        response = await self.client.post(
            "/api/v1/reports/generate",
            json={"symbol": symbol}
        )
        response.raise_for_status()
        return response.json()
    
    async def wait_for_task(self, task_id: str, timeout: int = 1800):
        start = datetime.now()
        while (datetime.now() - start).seconds < timeout:
            response = await self.client.get(f"/api/v1/tasks/{task_id}")
            data = response.json()
            
            if data["status"] in ["completed", "failed"]:
                return data
            
            await asyncio.sleep(10)
        
        raise TimeoutError("Task did not complete in time")
```

### JavaScript/TypeScript

```typescript
class ZorroAPI {
  constructor(
    private token: string,
    private baseUrl = 'https://api.zorrohq.com'
  ) {}

  async generateReport(symbol: string): Promise<any> {
    const response = await fetch(`${this.baseUrl}/api/v1/reports/generate`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${this.token}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ symbol })
    });
    
    if (!response.ok) {
      throw new Error(`API Error: ${response.statusText}`);
    }
    
    return response.json();
  }

  async pollTask(taskId: string, intervalMs = 10000): Promise<any> {
    return new Promise((resolve, reject) => {
      const interval = setInterval(async () => {
        try {
          const response = await fetch(
            `${this.baseUrl}/api/v1/tasks/${taskId}`,
            {
              headers: { 'Authorization': `Bearer ${this.token}` }
            }
          );
          
          const data = await response.json();
          
          if (data.status === 'completed') {
            clearInterval(interval);
            resolve(data);
          } else if (data.status === 'failed') {
            clearInterval(interval);
            reject(new Error(data.error));
          }
        } catch (error) {
          clearInterval(interval);
          reject(error);
        }
      }, intervalMs);
    });
  }
}
```

---

## API Versioning

The API uses URL versioning. Current version: `v1`

Future versions will be available at `/api/v2`, `/api/v3`, etc.

### Deprecation Policy

- APIs are supported for minimum 6 months after deprecation notice
- Deprecation notices sent via email and shown in API responses
- `X-API-Deprecation` header indicates deprecated endpoints

---

## Security

### Best Practices

1. **Never expose JWT tokens** in client-side code
2. **Use HTTPS** for all API calls
3. **Implement webhook signature verification**
4. **Store API keys in environment variables**
5. **Rotate tokens regularly**

### CORS Configuration

Production CORS settings:
```
Allowed Origins: https://zorrohq.com, https://app.zorrohq.com
Allowed Methods: GET, POST, PUT, DELETE
Allowed Headers: Authorization, Content-Type
```

---

## Support

- **Documentation**: https://docs.zorrohq.com
- **Status Page**: https://status.zorrohq.com
- **Support Email**: api-support@zorrohq.com
- **Discord**: https://discord.gg/zorrohq