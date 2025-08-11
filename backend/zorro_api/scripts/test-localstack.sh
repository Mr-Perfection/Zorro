#!/bin/bash
# Test script to verify LocalStack resources are created

echo "Testing LocalStack setup..."
echo "=========================="

# Set endpoint
ENDPOINT="http://localhost:4566"

# Test S3
echo ""
echo "Testing S3..."
aws --endpoint-url=$ENDPOINT s3 ls
echo "S3 buckets:"
aws --endpoint-url=$ENDPOINT s3 ls s3://zorro-dev/ 2>/dev/null && echo "✓ zorro-dev bucket exists" || echo "✗ zorro-dev bucket not found"

# Test SQS
echo ""
echo "Testing SQS..."
echo "SQS queues:"
aws --endpoint-url=$ENDPOINT sqs list-queues --region us-west-2

# Test specific queues
MAIN_QUEUE=$(aws --endpoint-url=$ENDPOINT sqs get-queue-url --queue-name zorro-report-generation.fifo --region us-west-2 2>/dev/null)
if [ $? -eq 0 ]; then
    echo "✓ Main queue exists: zorro-report-generation.fifo"
    
    # Get queue attributes
    aws --endpoint-url=$ENDPOINT sqs get-queue-attributes \
        --queue-url http://localhost:4566/000000000000/zorro-report-generation.fifo \
        --attribute-names All \
        --region us-west-2 \
        --output table
else
    echo "✗ Main queue not found"
fi

DLQ=$(aws --endpoint-url=$ENDPOINT sqs get-queue-url --queue-name zorro-report-generation-dlq.fifo --region us-west-2 2>/dev/null)
if [ $? -eq 0 ]; then
    echo "✓ DLQ exists: zorro-report-generation-dlq.fifo"
else
    echo "✗ DLQ not found"
fi

# Test Secrets Manager
echo ""
echo "Testing Secrets Manager..."
echo "Secrets:"
aws --endpoint-url=$ENDPOINT secretsmanager list-secrets --region us-west-2 --query 'SecretList[].Name' --output text

echo ""
echo "=========================="
echo "LocalStack test complete!"