# Zorro Daily Backend API

FastAPI backend service for Zorro Daily - AI-powered stock analysis and newsletter platform.

## Key Features

- **User-Owned Reports**: Each user can generate their own personalized reports for any stock
- **Reliable Processing**: AWS SQS FIFO queues ensure exactly-once message processing
- **Scalable Storage**: Reports stored in S3 for cost-effective, high-performance access
- **Idempotent Operations**: Prevents duplicate reports with task_id tracking
- **LLM Fallback**: Automatic failover from OpenAI to Anthropic for resilience
- **Event-Driven Architecture**: EventBridge Pipes trigger ECS tasks without Lambda overhead
- **Long-Running Support**: 45-minute timeout for comprehensive analysis

## Architecture Overview

The backend uses AWS SQS FIFO queues for reliable message processing and S3 for report storage. Long-running tasks (report generation) are processed by ECS Fargate workers triggered by EventBridge Pipes.

```
┌─────────────────────────────────────────────┐
│            Frontend (Next.js)                │
└────────────────┬────────────────────────────┘
                 │
┌────────────────▼────────────────────────────┐
│           FastAPI (ECS/Local)                │
│         - API Endpoints                      │
│         - Authentication                     │
│         - Report Request Submission          │
└────────────────┬────────────────────────────┘
                 │
┌────────────────▼────────────────────────────┐
│          AWS SQS FIFO Queue                  │
│     - Message deduplication                  │
│     - Exactly-once processing                │
│     - 45-minute visibility timeout           │
└────────────────┬────────────────────────────┘
                 │
┌────────────────▼────────────────────────────┐
│      AWS EventBridge Pipes                   │
│     - SQS to ECS Fargate routing             │
│     - Automatic task triggering              │
└────────────────┬────────────────────────────┘
                 │
┌────────────────▼────────────────────────────┐
│     ECS Fargate Worker (45 min timeout)      │
│     - Report Generation                      │
│     - LLM Orchestration                      │
│     - OpenAI → Anthropic Fallback            │
└────────────────┬────────────────────────────┘
                 │
         ┌───────▼───────┬──────────┐
         │  PostgreSQL   │    S3     │
         │  (Metadata)   │ (Content) │
         └───────────────┴──────────┘
```

## Project Structure

```
backend/zorro_api/
├── app/
│   ├── main.py              # FastAPI application
│   ├── config.py            # Environment configuration
│   ├── database.py          # Database connection
│   ├── api/
│   │   └── v1/
│   │       ├── reports.py   # Report endpoints
│   │       ├── tasks.py     # Task status endpoints
│   │       ├── users.py     # User management
│   │       ├── stocks.py    # Stock validation
│   │       └── email.py     # Email service
│   ├── models/              # SQLAlchemy models
│   ├── schemas/             # Pydantic schemas
│   └── services/            # Business logic
│       ├── llm_service.py  # LLM provider orchestration
│       └── report_service.py # Report generation
│
├── worker/
│   └── sqs_report_worker.py # SQS message processor
│
├── migrations/              # Alembic migrations
├── tests/                  # Test suite
├── requirements.txt        # Python dependencies
├── Dockerfile             # Multi-stage Docker build
├── docker-compose.yml     # Local development setup
├── .env.example          # Environment template
└── scripts/
    ├── run_local.sh      # Local startup script
    └── deploy_aws.sh     # AWS deployment script
```

## Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL 15+ (or Supabase account)
- Docker & Docker Compose (optional)
- AWS CLI (for production deployment)

### Local Development Setup

#### 1. Clone and Install

```bash
cd backend/zorro_api
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

#### 2. Environment Configuration

Copy `.env.example` to `.env.local`:

```bash
cp .env.example .env.local
```

Edit `.env.local`:

```env
# Database (Use Supabase or local PostgreSQL)
DATABASE_URL=postgresql://postgres:password@localhost:5432/zorro
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_ANON_KEY=xxx
SUPABASE_SERVICE_KEY=xxx

# LLM Providers
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4-turbo-preview
ANTHROPIC_API_KEY=sk-ant-...
ANTHROPIC_MODEL=claude-3-opus

# Environment
ENVIRONMENT=development
API_URL=http://localhost:8000
WORKER_MODE=sqs  # SQS for production, localstack for dev

# AWS Configuration (LocalStack for development)
USE_LOCALSTACK=true
AWS_ENDPOINT_URL=http://localhost:4566
SQS_QUEUE_URL=http://localhost:4566/000000000000/zorro-report-generation.fifo
AWS_ACCESS_KEY_ID=test
AWS_SECRET_ACCESS_KEY=test
AWS_REGION=us-west-2

# Security
JWT_SECRET_KEY=your-secret-key-here
CRON_API_KEY=your-cron-api-key
```

#### 3. Database Setup

##### Option A: Use Supabase (Recommended)
- Create a project at https://supabase.com
- Copy connection string to `.env.local`
- Run migrations:
```bash
alembic upgrade head
```

##### Option B: Local PostgreSQL
```bash
# Using Docker
docker run -d \
  --name zorro-postgres \
  -e POSTGRES_PASSWORD=localpass \
  -e POSTGRES_DB=zorro \
  -p 5432:5432 \
  postgres:15

# Run migrations
alembic upgrade head
```

#### 4. Start Services

##### Using Docker Compose (Recommended)
```bash
docker-compose up
```

This starts:
- API server on http://localhost:8000
- SQS worker for report generation
- PostgreSQL (if not using Supabase)
- LocalStack for AWS services (SQS, S3)

##### Manual Start
```bash
# Terminal 1: API Server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Terminal 2: Worker Process
python -m worker.sqs_report_worker
```

#### 5. Verify Installation

```bash
# Health check
curl http://localhost:8000/api/v1/health

# API Documentation
open http://localhost:8000/docs
```

## Database Schema

### Core Tables

```sql
-- Task queue and results
CREATE TABLE tasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    type VARCHAR(50) NOT NULL,
    status VARCHAR(20) DEFAULT 'pending',
    payload JSONB NOT NULL,
    result JSONB,
    error TEXT,
    attempts INT DEFAULT 0,
    max_attempts INT DEFAULT 3,
    provider_used VARCHAR(20),
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);

-- User-owned reports (each user can generate their own)
CREATE TABLE reports (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id),
    stock_symbol VARCHAR(10) NOT NULL,
    date DATE NOT NULL,
    recommendation VARCHAR(10),
    confidence_score INT,
    content_url TEXT,  -- S3 URL for report content
    task_id UUID REFERENCES tasks(id),
    provider_used VARCHAR(50),
    generated_at TIMESTAMP DEFAULT NOW(),
    INDEX idx_user_reports(user_id, date, stock_symbol)
);

-- Users table
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    name VARCHAR(255),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- User profiles
CREATE TABLE profiles (
    id UUID PRIMARY KEY,
    user_id UUID NOT NULL UNIQUE,
    persona_type VARCHAR(50),
    created_at TIMESTAMP DEFAULT NOW()
);
```

## API Development

### Creating New Endpoints

1. **Define Schema** (`app/schemas/`)
```python
# app/schemas/report.py
from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class ReportCreate(BaseModel):
    symbol: str

class ReportResponse(BaseModel):
    id: str
    symbol: str
    date: str
    recommendation: str
    confidence_score: int
    generated_at: datetime
```

2. **Create Endpoint** (`app/api/v1/`)
```python
# app/api/v1/reports.py
from fastapi import APIRouter, Depends, HTTPException
from app.schemas.report import ReportCreate, ReportResponse
from app.services.report_service import ReportService

router = APIRouter()

@router.post("/generate", response_model=dict)
async def generate_report(
    request: ReportCreate,
    service: ReportService = Depends()
):
    """Submit report generation task"""
    task = await service.create_task(request.symbol)
    return {
        "status": "queued",
        "task_id": str(task.id),
        "message": "Report generation started"
    }
```

3. **Implement Service** (`app/services/`)
```python
# app/services/report_service.py
class ReportService:
    async def create_task(self, symbol: str) -> Task:
        # Check if report exists
        existing = await self.check_existing_report(symbol)
        if existing:
            return existing
        
        # Create task in database
        task = await self.db.create_task(
            type="report_generation",
            payload={"symbol": symbol}
        )
        return task
```

## Worker Process

The SQS worker processes report generation messages with idempotency and error handling:

```python
# worker/sqs_report_worker.py
class SQSReportWorker:
    async def process_message(self, message):
        # Validate message
        task_id = message.get('task_id')
        symbol = message.get('symbol')
        user_id = message.get('user_id')
        
        # Check for existing report (idempotency)
        existing = await self.check_existing_report(task_id)
        if existing:
            return existing
        
        # Generate report with LLM fallback
        result = await self.generate_with_fallback(symbol)
        
        # Store in database first
        report = await self.save_report_metadata(user_id, symbol, task_id)
        
        # Then upload to S3
        s3_url = await self.upload_to_s3(report.id, result)
        await self.update_report_url(report.id, s3_url)
```

## LLM Provider Fallback

Simple two-provider fallback system:

```python
# app/services/llm_service.py
class LLMService:
    async def generate_analysis(self, symbol: str) -> dict:
        try:
            # Primary: OpenAI
            return await self.openai_client.generate(symbol)
        except Exception as e:
            logger.warning(f"OpenAI failed: {e}")
            
            # Fallback: Anthropic
            try:
                return await self.anthropic_client.generate(symbol)
            except Exception as e:
                logger.error(f"All providers failed: {e}")
                raise
```

## Production Deployment (AWS)

### Infrastructure Components

- **ECS Fargate**: API service and worker tasks (45-minute timeout)
- **SQS FIFO Queue**: Reliable message processing with deduplication
- **EventBridge Pipes**: Direct SQS to ECS integration (no Lambda)
- **S3**: Report content storage (zorro-prod/reports/ or zorro-dev/reports/)
- **RDS/Supabase**: PostgreSQL for metadata and user data
- **Secrets Manager**: API keys and database credentials
- **CloudWatch**: Logs, metrics, and dead letter queue monitoring

### Deployment Steps

1. **Build and Push Docker Image**
```bash
# Build image
docker build -t zorro-api .

# Tag for ECR
docker tag zorro-api:latest xxx.dkr.ecr.us-east-1.amazonaws.com/zorro-api:latest

# Push to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin xxx.dkr.ecr.us-east-1.amazonaws.com
docker push xxx.dkr.ecr.us-east-1.amazonaws.com/zorro-api:latest
```

2. **Deploy Infrastructure with Terraform**
```bash
cd infrastructure/terraform

# Initialize Terraform
terraform init

# Review planned changes
terraform plan

# Apply infrastructure
terraform apply

# Output important values
terraform output
```

3. **Update ECS Service**
```bash
# Force new deployment after image update
aws ecs update-service \
  --cluster zorro-cluster-production \
  --service zorro-api \
  --force-new-deployment
```

4. **Test Report Generation**
```bash
# Send test message to SQS
aws sqs send-message \
  --queue-url $(terraform output -raw report_generation_queue_url) \
  --message-body '{"type":"report","symbol":"AAPL","user_id":"test-user","task_id":"test-123"}' \
  --message-group-id "report-generation"
```

## Testing

### Unit Tests
```bash
pytest tests/unit -v
```

### Integration Tests
```bash
pytest tests/integration -v
```

### Load Testing
```bash
locust -f tests/load/locustfile.py --host=http://localhost:8000
```

### Manual Testing
```bash
# Generate report
curl -X POST http://localhost:8000/api/v1/reports/generate \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{"symbol": "NVDA"}'

# Check task status
curl http://localhost:8000/api/v1/tasks/{task_id} \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Monitoring

### Health Checks
- `/api/v1/health` - Overall system health
- `/api/v1/health/db` - Database connectivity
- `/api/v1/health/providers` - LLM provider status

### Metrics
- Task queue depth
- Average processing time
- Provider failure rate
- API response times

### Logging
```python
# Structured logging with context
import structlog

logger = structlog.get_logger()

logger.info(
    "report_generated",
    symbol=symbol,
    duration_seconds=duration,
    provider="openai",
    task_id=task_id
)
```

## Troubleshooting

### Common Issues

#### 1. Task Stuck in Processing
```sql
-- Find stuck tasks (processing > 1 hour)
SELECT * FROM tasks 
WHERE status = 'processing' 
AND started_at < NOW() - INTERVAL '1 hour';

-- Reset stuck tasks
UPDATE tasks 
SET status = 'pending', started_at = NULL 
WHERE status = 'processing' 
AND started_at < NOW() - INTERVAL '1 hour';
```

#### 2. LLM Provider Failures
```python
# Check provider health
curl http://localhost:8000/api/v1/health/providers

# View recent failures
SELECT * FROM tasks 
WHERE status = 'failed' 
AND error LIKE '%provider%'
ORDER BY created_at DESC 
LIMIT 10;
```

#### 3. Database Connection Issues
```bash
# Test connection
psql $DATABASE_URL -c "SELECT 1"

# Check connection pool
curl http://localhost:8000/api/v1/health/db
```

## Environment Variables

### Required
- `DATABASE_URL` - PostgreSQL connection string
- `OPENAI_API_KEY` - OpenAI API key
- `ANTHROPIC_API_KEY` - Anthropic API key
- `JWT_SECRET_KEY` - JWT signing key

### Optional
- `SUPABASE_URL` - Supabase project URL
- `SUPABASE_ANON_KEY` - Supabase anonymous key
- `SENDGRID_API_KEY` - SendGrid API key
- `WORKER_MODE` - `polling` or `triggered`
- `TASK_TIMEOUT_MINUTES` - Max task runtime (default: 45)
- `LOG_LEVEL` - `DEBUG`, `INFO`, `WARNING`, `ERROR`

## Contributing

1. Create feature branch
2. Write tests
3. Update documentation
4. Submit PR

### Code Style
```bash
# Format code
black app/ worker/

# Lint
ruff check app/ worker/

# Type check
mypy app/ worker/
```

## License

Proprietary - Zorro HQ, Inc.

## Support

- API Documentation: https://docs.zorrohq.com
- Discord: https://discord.gg/zorrohq
- Email: api-support@zorrohq.com