# Zorro Infrastructure (Terraform)

## Architecture Overview

This Terraform configuration sets up an event-driven, serverless architecture for processing AI-powered stock analysis reports with separated concerns for report generation and email delivery.

### Components

1. **Two SQS FIFO Queues**
   - **Report Generation Queue** (`zorro-report-generation.fifo`)
     - For long-running AI analysis tasks
     - 45-minute visibility timeout
     - Exactly-once processing with content-based deduplication
   - **Email Sending Queue** (`zorro-email-sending.fifo`)
     - For quick email dispatch
     - 5-minute visibility timeout
     - Batch processing up to 10 emails

2. **S3 Buckets** (`zorro-prod` / `zorro-dev`)
   - Stores report content (JSON files)
   - Server-side encryption (AES256)
   - Versioning enabled
   - 2-year retention policy
   - Organized by date: `reports/YYYY/MM/DD/{report-id}.json`

3. **EventBridge Pipes** (Event-driven, no polling!)
   - **Pipe 1**: Report Generation Queue → ECS Fargate
     - Automatically launches Fargate tasks when messages arrive
     - One message triggers one ECS task
   - **Pipe 2**: Email Sending Queue → Lambda
     - Batches up to 10 emails for efficient processing
     - 5-second batching window

4. **ECS Fargate** (Report Generation)
   - Handles long-running LLM analysis (up to 45 minutes)
   - Generates one report per stock per day (deduplication)
   - Stores report in S3
   - Sends message to email queue when complete
   - No minimum tasks - scales to 0 (cost-efficient)

5. **Lambda Function** (Email Sending)
   - Quick email dispatch (< 1 minute)
   - Retrieves report from S3
   - Sends via SendGrid
   - Tracks delivery in database

6. **Secrets Manager**
   - Stores sensitive configuration (API keys, database URLs)
   - Automatically injected into ECS tasks and Lambda

## Message Flow

```
User Request (multiple users can request same stock)
    ↓
API creates task + sends to Report Generation Queue
    ↓
EventBridge Pipe triggers ECS Fargate task
    ↓
Fargate: Check if report exists for today
    ├─ Yes: Skip generation
    └─ No: Generate with LLM → Store in S3
    ↓
Send message to Email Queue (per user)
    ↓
EventBridge Pipe triggers Lambda
    ↓
Lambda: Retrieve from S3 → Send Email → Mark delivered
```

## Deduplication Strategy

- **One report per stock per day**: Database unique constraint ensures single report
- **Multiple users, same stock**: All users receive the same generated report
- **FIFO queues**: Content-based deduplication prevents duplicate processing
- **Idempotent operations**: Safe to retry without side effects

## Deployment

### Prerequisites

1. Install Terraform:
```bash
brew install terraform
```

2. Configure AWS credentials:
```bash
aws configure
```

3. Create ECR repository and push Docker image:
```bash
# Create ECR repository
aws ecr create-repository --repository-name zorro-worker --region us-west-2

# Build and push Docker image
cd ../../
docker build -f Dockerfile.worker -t zorro-worker .
aws ecr get-login-password --region us-west-2 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-west-2.amazonaws.com
docker tag zorro-worker:latest <account-id>.dkr.ecr.us-west-2.amazonaws.com/zorro-worker:latest
docker push <account-id>.dkr.ecr.us-west-2.amazonaws.com/zorro-worker:latest
```

4. Package Lambda functions:
```bash
# Package email sender Lambda
cd ../../lambda
zip lambda_email_sender.zip email_sender.py requirements.txt
mv lambda_email_sender.zip ../infrastructure/terraform/
```

### Deploy Infrastructure

1. Initialize Terraform:
```bash
cd infrastructure/terraform
terraform init
```

2. Create terraform.tfvars:
```hcl
aws_region         = "us-west-2"
environment        = "production"
vpc_id            = "vpc-xxxxx"
private_subnet_ids = ["subnet-xxxxx", "subnet-yyyyy"]
ecr_repository_url = "<account-id>.dkr.ecr.us-west-2.amazonaws.com/zorro-worker"

# Sensitive values (or use environment variables)
database_url      = "postgresql://..."
openai_api_key    = "sk-..."
anthropic_api_key = "sk-ant-..."
sendgrid_api_key  = "SG...."
```

3. Plan deployment:
```bash
terraform plan
```

4. Apply:
```bash
terraform apply
```

## Queue URLs

After deployment, get queue URLs from outputs:
```bash
terraform output report_generation_queue_url
terraform output email_sending_queue_url
```

## Monitoring

### CloudWatch Dashboards
- Report generation queue depth and message age
- Email sending queue depth
- ECS task launches and completions
- Lambda invocations and errors
- S3 storage usage
- Dead letter queue messages

### Alarms
- Dead letter queue has messages (immediate alert)
- Report generation queue depth > 100
- Email queue depth > 500
- ECS task failures
- Lambda errors > 1%

## Cost Optimization

1. **No idle costs**: 
   - ECS tasks only run when processing
   - Lambda only charges per invocation
   - No minimum ECS tasks

2. **Efficient batching**:
   - Email Lambda processes up to 10 emails at once
   - Report deduplication prevents redundant generation

3. **Storage optimization**:
   - S3 lifecycle deletes reports after 2 years
   - Single report serves multiple users

4. **Reserved capacity options**:
   - Consider Lambda reserved concurrency for predictable workloads
   - Fargate Spot for 70% cost savings (if interruption tolerant)

## Local Development

For local development, use LocalStack:

```bash
# Start LocalStack
docker-compose up localstack

# Configure worker for LocalStack
export USE_LOCALSTACK=true
export SQS_ENDPOINT_URL=http://localhost:4566
export S3_ENDPOINT_URL=http://localhost:4566

# Create local queues
aws --endpoint-url=http://localhost:4566 sqs create-queue \
  --queue-name zorro-report-generation.fifo \
  --attributes FifoQueue=true,ContentBasedDeduplication=true

aws --endpoint-url=http://localhost:4566 sqs create-queue \
  --queue-name zorro-email-sending.fifo \
  --attributes FifoQueue=true,ContentBasedDeduplication=true

# Create local S3 bucket
aws --endpoint-url=http://localhost:4566 s3 mb s3://zorro-dev
```

## Testing

### Send test message to report generation queue:
```bash
aws sqs send-message \
  --queue-url $(terraform output -raw report_generation_queue_url) \
  --message-body '{"type":"report_generation","symbol":"AAPL","user_id":"123","task_id":"456"}' \
  --message-group-id "report" \
  --message-deduplication-id "test-$(date +%s)"
```

### Check ECS task logs:
```bash
aws logs tail /ecs/zorro-report-generator --follow
```

### Check Lambda logs:
```bash
aws logs tail /aws/lambda/zorro-email-sender --follow
```

### Monitor queue depth:
```bash
# Report generation queue
aws sqs get-queue-attributes \
  --queue-url $(terraform output -raw report_generation_queue_url) \
  --attribute-names ApproximateNumberOfMessages

# Email sending queue  
aws sqs get-queue-attributes \
  --queue-url $(terraform output -raw email_sending_queue_url) \
  --attribute-names ApproximateNumberOfMessages
```

## Troubleshooting

### ECS task not launching
- Check EventBridge Pipe status: `aws pipes describe-pipe --name zorro-report-generation-to-ecs`
- Verify IAM permissions
- Check CloudWatch logs for pipe errors

### Lambda not triggering
- Check EventBridge Pipe status: `aws pipes describe-pipe --name zorro-email-sending-to-lambda`
- Verify Lambda function exists and has correct permissions
- Check Lambda CloudWatch logs

### Messages in dead letter queue
- Check original queue for processing errors
- Review ECS/Lambda logs for failure reasons
- Manually move messages back to main queue after fixing issues

### Report not generating
- Check if report already exists for the day (deduplication working)
- Verify LLM API keys in Secrets Manager
- Check ECS task has internet access for API calls

## Architecture Benefits

1. **Event-driven**: No polling, immediate processing when messages arrive
2. **Separation of concerns**: Long tasks (Fargate) vs quick tasks (Lambda)
3. **Cost-efficient**: Pay only for actual processing time
4. **Scalable**: Handles spikes automatically
5. **Reliable**: FIFO queues with exactly-once processing
6. **Maintainable**: Clear separation between infrastructure and application code