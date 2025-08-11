# ECS Service for SQS Worker
resource "aws_ecs_service" "sqs_worker" {
  name            = "zorro-sqs-worker"
  cluster         = aws_ecs_cluster.zorro.id
  task_definition = aws_ecs_task_definition.report_generator.arn
  desired_count   = 1 # Start with 1, will auto-scale based on queue
  launch_type     = "FARGATE"

  network_configuration {
    subnets          = var.private_subnet_ids
    security_groups  = [aws_security_group.ecs_tasks.id]
    assign_public_ip = false
  }

  # Allow service to be updated by auto-scaling
  lifecycle {
    ignore_changes = [desired_count]
  }

  tags = {
    Name = "zorro-sqs-worker-service"
  }
}

# Auto-scaling target
resource "aws_appautoscaling_target" "ecs_target" {
  max_capacity       = 20 # Maximum number of tasks
  min_capacity       = 0  # Scale to 0 when no messages
  resource_id        = "service/${aws_ecs_cluster.zorro.name}/${aws_ecs_service.sqs_worker.name}"
  scalable_dimension = "ecs:service:DesiredCount"
  service_namespace  = "ecs"
}

# Auto-scaling policy based on SQS queue depth
resource "aws_appautoscaling_policy" "ecs_policy_sqs" {
  name               = "scale-based-on-sqs-queue"
  policy_type        = "TargetTrackingScaling"
  resource_id        = aws_appautoscaling_target.ecs_target.resource_id
  scalable_dimension = aws_appautoscaling_target.ecs_target.scalable_dimension
  service_namespace  = aws_appautoscaling_target.ecs_target.service_namespace

  target_tracking_scaling_policy_configuration {
    predefined_metric_specification {
      predefined_metric_type = "ECSServiceAverageCPUUtilization"
    }
    target_value = 70.0
  }
}

# Custom metric for SQS-based scaling
resource "aws_appautoscaling_policy" "ecs_policy_sqs_custom" {
  name               = "scale-based-on-sqs-messages"
  policy_type        = "StepScaling"
  resource_id        = aws_appautoscaling_target.ecs_target.resource_id
  scalable_dimension = aws_appautoscaling_target.ecs_target.scalable_dimension
  service_namespace  = aws_appautoscaling_target.ecs_target.service_namespace

  step_scaling_policy_configuration {
    adjustment_type         = "ExactCapacity"
    cooldown                = 60
    metric_aggregation_type = "Average"

    # Scale to 0 when no messages
    step_adjustment {
      metric_interval_upper_bound = 0
      scaling_adjustment          = 0
    }

    # 1 task for 1-10 messages
    step_adjustment {
      metric_interval_lower_bound = 0
      metric_interval_upper_bound = 10
      scaling_adjustment          = 1
    }

    # 2 tasks for 10-50 messages
    step_adjustment {
      metric_interval_lower_bound = 10
      metric_interval_upper_bound = 50
      scaling_adjustment          = 2
    }

    # 5 tasks for 50-100 messages
    step_adjustment {
      metric_interval_lower_bound = 50
      metric_interval_upper_bound = 100
      scaling_adjustment          = 5
    }

    # 10 tasks for 100-500 messages
    step_adjustment {
      metric_interval_lower_bound = 100
      metric_interval_upper_bound = 500
      scaling_adjustment          = 10
    }

    # 20 tasks for 500+ messages
    step_adjustment {
      metric_interval_lower_bound = 500
      scaling_adjustment          = 20
    }
  }
}

# CloudWatch alarm for SQS queue depth
resource "aws_cloudwatch_metric_alarm" "sqs_queue_depth" {
  alarm_name          = "zorro-sqs-queue-depth-for-scaling"
  comparison_operator = "GreaterThanOrEqualToThreshold"
  evaluation_periods  = "1"
  metric_name         = "ApproximateNumberOfMessages"
  namespace           = "AWS/SQS"
  period              = "60"
  statistic           = "Average"
  threshold           = "0"
  alarm_description   = "Trigger ECS scaling based on SQS queue depth"

  dimensions = {
    QueueName = aws_sqs_queue.zorro_tasks.name
  }

  alarm_actions = [aws_appautoscaling_policy.ecs_policy_sqs_custom.arn]
  ok_actions    = [aws_appautoscaling_policy.ecs_policy_sqs_custom.arn]
}

# Alternative: Using custom CloudWatch metric for more precise scaling
resource "aws_cloudwatch_log_metric_filter" "sqs_messages_per_task" {
  name           = "messages-per-task"
  log_group_name = aws_cloudwatch_log_group.ecs_tasks.name
  pattern        = "[time, request_id, level, msg = \"Messages in queue:*\", count]"

  metric_transformation {
    name      = "MessagesPerTask"
    namespace = "Zorro/SQS"
    value     = "$count"
  }
}