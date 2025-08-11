# EventBridge Pipe for SQS to ECS integration
# This enables event-driven processing without Lambda polling

# Data source for AWS account ID
data "aws_caller_identity" "current" {}

# ============================================
# Report Generation Pipeline (SQS -> ECS Fargate)
# ============================================

# IAM Role for Report Generation Pipe
resource "aws_iam_role" "report_generation_pipe" {
  name = "zorro-report-generation-pipe-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Principal = {
        Service = "pipes.amazonaws.com"
      }
      Action = "sts:AssumeRole"
    }]
  })

  tags = {
    Name = "zorro-report-generation-pipe-role"
    Environment = var.environment
  }
}

# IAM Policy for Report Generation Pipe
resource "aws_iam_role_policy" "report_generation_pipe_policy" {
  role = aws_iam_role.report_generation_pipe.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "sqs:ReceiveMessage",
          "sqs:DeleteMessage",
          "sqs:GetQueueAttributes"
        ]
        Resource = aws_sqs_queue.report_generation.arn
      },
      {
        Effect = "Allow"
        Action = [
          "ecs:RunTask"
        ]
        Resource = aws_ecs_task_definition.report_generator.arn
        Condition = {
          ArnLike = {
            "ecs:cluster" = aws_ecs_cluster.zorro.arn
          }
        }
      },
      {
        Effect = "Allow"
        Action = [
          "iam:PassRole"
        ]
        Resource = [
          aws_iam_role.ecs_task_execution.arn,
          aws_iam_role.ecs_task.arn
        ]
      }
    ]
  })
}

# EventBridge Pipe: SQS Report Generation -> ECS Fargate
resource "aws_pipes_pipe" "report_generation_to_ecs" {
  name     = "zorro-report-generation-to-ecs"
  role_arn = aws_iam_role.report_generation_pipe.arn

  # Source: Report Generation SQS Queue
  source = aws_sqs_queue.report_generation.arn

  source_parameters {
    sqs_queue_parameters {
      batch_size                         = 1 # One message per ECS task
      maximum_batching_window_in_seconds = 0 # No batching delay - immediate processing
    }
  }

  # Target: ECS Fargate Task
  target = aws_ecs_cluster.zorro.arn

  target_parameters {
    ecs_task_parameters {
      task_definition_arn = aws_ecs_task_definition.report_generator.arn
      task_count          = 1
      launch_type         = "FARGATE"
      platform_version    = "LATEST"

      network_configuration {
        aws_vpc_configuration {
          subnets          = var.private_subnet_ids
          security_groups  = [aws_security_group.ecs_tasks.id]
          assign_public_ip = "DISABLED"
        }
      }

      # ECS will automatically receive the message from SQS
      # The worker will poll SQS directly rather than using environment variables
    }
  }

  tags = {
    Name        = "zorro-report-generation-pipe"
    Description = "Route report generation messages to ECS Fargate"
    Environment = var.environment
  }
}

# CloudWatch Log Group for Pipe Events (for debugging)
resource "aws_cloudwatch_log_group" "pipe_logs" {
  name              = "/aws/vendedlogs/pipes/zorro-report-generation"
  retention_in_days = 7

  tags = {
    Name = "zorro-report-generation-pipe-logs"
    Environment = var.environment
  }
}