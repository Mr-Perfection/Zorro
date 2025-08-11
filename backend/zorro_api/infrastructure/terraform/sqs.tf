# SQS FIFO Queue for report generation (long-running)
resource "aws_sqs_queue" "report_generation" {
  name                        = "zorro-report-generation.fifo"
  fifo_queue                  = true
  content_based_deduplication = true
  deduplication_scope         = "queue"
  fifo_throughput_limit       = "perQueue"

  # Message retention and visibility
  message_retention_seconds  = 86400 # 1 day
  visibility_timeout_seconds = 2700  # 45 minutes (for long-running tasks)
  receive_wait_time_seconds  = 20    # Long polling

  # Redrive policy for failed messages
  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.report_generation_dlq.arn
    maxReceiveCount     = 3
  })

  tags = {
    Name = "zorro-report-generation-queue"
    Environment = var.environment
  }
}

# Dead Letter Queue for report generation
resource "aws_sqs_queue" "report_generation_dlq" {
  name                      = "zorro-report-generation-dlq.fifo"
  fifo_queue                = true
  message_retention_seconds = 1209600 # 14 days

  tags = {
    Name = "zorro-report-generation-dead-letter-queue"
    Environment = var.environment
  }
}

# CloudWatch alarm for DLQ monitoring
resource "aws_cloudwatch_metric_alarm" "report_dlq_messages" {
  alarm_name          = "zorro-report-dlq-messages"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "1"
  metric_name         = "ApproximateNumberOfMessagesVisible"
  namespace           = "AWS/SQS"
  period              = "300"
  statistic           = "Average"
  threshold           = "0"
  alarm_description   = "Alert when messages are in report generation DLQ"

  dimensions = {
    QueueName = aws_sqs_queue.report_generation_dlq.name
  }
}

# CloudWatch alarm for high queue depth
resource "aws_cloudwatch_metric_alarm" "report_queue_depth" {
  alarm_name          = "zorro-report-queue-depth"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "ApproximateNumberOfMessagesVisible"
  namespace           = "AWS/SQS"
  period              = "300"
  statistic           = "Average"
  threshold           = "100"
  alarm_description   = "Alert when report queue has too many messages"

  dimensions = {
    QueueName = aws_sqs_queue.report_generation.name
  }
}