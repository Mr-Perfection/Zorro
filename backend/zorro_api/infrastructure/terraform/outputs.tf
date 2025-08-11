output "report_generation_queue_url" {
  description = "URL of the report generation SQS FIFO queue"
  value       = aws_sqs_queue.report_generation.url
}

output "report_generation_queue_arn" {
  description = "ARN of the report generation SQS FIFO queue"
  value       = aws_sqs_queue.report_generation.arn
}

output "s3_bucket_name" {
  description = "Name of the S3 bucket for reports"
  value       = var.environment == "production" ? aws_s3_bucket.reports_prod[0].id : aws_s3_bucket.reports_dev[0].id
}

output "ecs_cluster_name" {
  description = "Name of the ECS cluster"
  value       = aws_ecs_cluster.zorro.name
}


output "task_definition_arn" {
  description = "ARN of the ECS task definition"
  value       = aws_ecs_task_definition.report_generator.arn
}

output "cloudwatch_log_group" {
  description = "CloudWatch log group for ECS tasks"
  value       = aws_cloudwatch_log_group.ecs_tasks.name
}

output "report_generation_pipe_arn" {
  description = "ARN of the report generation EventBridge Pipe"
  value       = aws_pipes_pipe.report_generation_to_ecs.arn
}