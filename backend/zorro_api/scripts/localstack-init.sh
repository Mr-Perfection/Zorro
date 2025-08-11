#!/bin/bash
# LocalStack initialization script for Zorro API
# Creates necessary AWS resources for local development
set -e  # Exit on error

echo "Initializing LocalStack resources..."

# Wait for LocalStack to be ready
echo "Waiting for LocalStack to be ready..."
sleep 10

# Set region
export AWS_DEFAULT_REGION=us-west-2

# Create S3 bucket for reports
echo "Creating S3 bucket..."
awslocal s3 mb s3://zorro-dev || echo "Bucket zorro-dev already exists"

# Enable versioning on the bucket
echo "Enabling S3 bucket versioning..."
awslocal s3api put-bucket-versioning \
  --bucket zorro-dev \
  --versioning-configuration Status=Enabled || echo "Versioning already configured"

# Create report generation FIFO queue with DLQ
echo "Creating SQS queues..."

# Create Dead Letter Queue first with simplified attributes
echo "Creating Dead Letter Queue..."
awslocal sqs create-queue \
  --queue-name zorro-report-generation-dlq.fifo \
  --attributes FifoQueue=true,MessageRetentionPeriod=1209600 \
  || echo "DLQ already exists"

# Create main report generation queue with simplified attributes
echo "Creating main report generation queue..."
awslocal sqs create-queue \
  --queue-name zorro-report-generation.fifo \
  --attributes FifoQueue=true,ContentBasedDeduplication=true,VisibilityTimeout=2700,MessageRetentionPeriod=86400,ReceiveMessageWaitTimeSeconds=20 \
  || echo "Queue already exists"

# Get DLQ ARN and set redrive policy separately
echo "Setting up redrive policy..."
DLQ_ARN=$(awslocal sqs get-queue-attributes \
  --queue-url http://localhost:4566/000000000000/zorro-report-generation-dlq.fifo \
  --attribute-names QueueArn \
  --query 'Attributes.QueueArn' \
  --output text 2>/dev/null || echo "arn:aws:sqs:us-west-2:000000000000:zorro-report-generation-dlq.fifo")

# Set redrive policy
awslocal sqs set-queue-attributes \
  --queue-url http://localhost:4566/000000000000/zorro-report-generation.fifo \
  --attributes "{\"RedrivePolicy\":\"{\\\"deadLetterTargetArn\\\":\\\"${DLQ_ARN}\\\",\\\"maxReceiveCount\\\":\\\"3\\\"}\"}" \
  || echo "Redrive policy already set"

# Create secrets in Secrets Manager (for local testing)
echo "Creating secrets..."

# Database URL
awslocal secretsmanager create-secret \
  --name zorro/database_url \
  --secret-string "postgresql://postgres:localpass@postgres:5432/zorro" \
  --region us-west-2 || true

# OpenAI API Key (placeholder for local testing)
awslocal secretsmanager create-secret \
  --name zorro/openai_api_key \
  --secret-string "sk-local-test-key" \
  --region us-west-2 || true

# Anthropic API Key (placeholder for local testing)
awslocal secretsmanager create-secret \
  --name zorro/anthropic_api_key \
  --secret-string "sk-ant-local-test-key" \
  --region us-west-2 || true

echo "LocalStack initialization complete!"

# List created resources
echo ""
echo "Created resources:"
echo "- S3 Bucket: zorro-dev"
echo "- SQS Queue: zorro-report-generation.fifo"
echo "- SQS DLQ: zorro-report-generation-dlq.fifo"
echo "- Secrets: database_url, openai_api_key, anthropic_api_key"

# Display queue URLs
echo ""
echo "Queue URLs:"
awslocal sqs list-queues --region us-west-2