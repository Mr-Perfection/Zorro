# LocalStack Setup Guide

LocalStack provides local AWS service emulation for development and testing.

## Prerequisites

- Docker and Docker Compose installed
- AWS CLI installed (`brew install awscli`)
- Port 4566 available

## Setup Instructions

### 1. Copy Environment File

```bash
cp .env.local.example .env.local
```

Update the `.env.local` file with your actual API keys if you want to test with real LLM providers.

### 2. Start LocalStack

Start LocalStack first to ensure it's ready:

```bash
docker-compose up localstack
```

Wait for the message "LocalStack initialization complete!" in the logs.

### 3. Verify LocalStack Resources

In a new terminal, test that resources were created:

```bash
./scripts/test-localstack.sh
```

You should see:
- ✓ zorro-dev bucket exists
- ✓ Main queue exists: zorro-report-generation.fifo
- ✓ DLQ exists: zorro-report-generation-dlq.fifo

### 4. Start All Services

```bash
docker-compose up
```

This starts:
- PostgreSQL database
- LocalStack (AWS services)
- API service
- Worker service

## Testing LocalStack Services

### Test S3

```bash
# List buckets
aws --endpoint-url=http://localhost:4566 s3 ls

# Upload a test file
echo "test" > test.txt
aws --endpoint-url=http://localhost:4566 s3 cp test.txt s3://zorro-dev/test.txt

# List bucket contents
aws --endpoint-url=http://localhost:4566 s3 ls s3://zorro-dev/
```

### Test SQS

```bash
# List queues
aws --endpoint-url=http://localhost:4566 sqs list-queues

# Send a test message
aws --endpoint-url=http://localhost:4566 sqs send-message \
  --queue-url http://localhost:4566/000000000000/zorro-report-generation.fifo \
  --message-body '{"type":"report_generation","symbol":"AAPL","user_id":"test-123"}' \
  --message-group-id "report" \
  --message-deduplication-id "test-$(date +%s)"

# Receive messages
aws --endpoint-url=http://localhost:4566 sqs receive-message \
  --queue-url http://localhost:4566/000000000000/zorro-report-generation.fifo
```

## Troubleshooting

### LocalStack not starting

1. Check Docker is running
2. Clear volumes: `docker-compose down -v`
3. Check ports: `lsof -i :4566`
4. Check logs: `docker-compose logs localstack`

### Resources not created

1. Check init script permissions: `ls -la scripts/localstack-init.sh`
2. Run init script manually:
   ```bash
   docker-compose exec localstack /etc/localstack/init/ready.d/init.sh
   ```

### Connection refused errors

1. Ensure LocalStack health check passes:
   ```bash
   curl http://localhost:4566/_localstack/health
   ```
2. Check service is using correct endpoint:
   - From host: `http://localhost:4566`
   - From Docker container: `http://localstack:4566`

### Queue not found

1. List all queues:
   ```bash
   aws --endpoint-url=http://localhost:4566 sqs list-queues
   ```
2. Recreate queue:
   ```bash
   aws --endpoint-url=http://localhost:4566 sqs create-queue \
     --queue-name zorro-report-generation.fifo \
     --attributes FifoQueue=true,ContentBasedDeduplication=true
   ```

## Clean Up

To clean up all LocalStack resources and data:

```bash
docker-compose down -v
rm -rf /tmp/localstack
```

## Environment Variables

Key LocalStack-related environment variables in `.env.local`:

- `USE_LOCALSTACK=true` - Enable LocalStack integration
- `AWS_ENDPOINT_URL=http://localstack:4566` - LocalStack endpoint from containers
- `SQS_ENDPOINT_URL=http://localstack:4566` - SQS specific endpoint
- `S3_ENDPOINT_URL=http://localstack:4566` - S3 specific endpoint
- `AWS_ACCESS_KEY_ID=test` - Dummy credentials for LocalStack
- `AWS_SECRET_ACCESS_KEY=test` - Dummy credentials for LocalStack

## Development Workflow

1. Make changes to your code
2. Services auto-reload (API has hot reload enabled)
3. Test with LocalStack services
4. Check logs: `docker-compose logs -f [service]`

## Useful Commands

```bash
# View all logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f localstack
docker-compose logs -f api
docker-compose logs -f worker

# Restart a service
docker-compose restart api

# Execute commands in container
docker-compose exec api python -c "from app.services.sqs_service import sqs_service; print(sqs_service.queue_url)"

# Clean restart
docker-compose down && docker-compose up
```