# Secrets Manager for sensitive configuration

resource "aws_secretsmanager_secret" "database_url" {
  name                    = "zorro/database_url"
  recovery_window_in_days = 7

  tags = {
    Name = "zorro-database-url"
  }
}

resource "aws_secretsmanager_secret_version" "database_url" {
  secret_id     = aws_secretsmanager_secret.database_url.id
  secret_string = var.database_url
}

resource "aws_secretsmanager_secret" "openai_api_key" {
  name                    = "zorro/openai_api_key"
  recovery_window_in_days = 7

  tags = {
    Name = "zorro-openai-api-key"
  }
}

resource "aws_secretsmanager_secret_version" "openai_api_key" {
  secret_id     = aws_secretsmanager_secret.openai_api_key.id
  secret_string = var.openai_api_key
}

resource "aws_secretsmanager_secret" "anthropic_api_key" {
  name                    = "zorro/anthropic_api_key"
  recovery_window_in_days = 7

  tags = {
    Name = "zorro-anthropic-api-key"
  }
}

resource "aws_secretsmanager_secret_version" "anthropic_api_key" {
  secret_id     = aws_secretsmanager_secret.anthropic_api_key.id
  secret_string = var.anthropic_api_key
}