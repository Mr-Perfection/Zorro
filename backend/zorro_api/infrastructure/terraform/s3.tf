# S3 Buckets for report storage
resource "aws_s3_bucket" "reports_prod" {
  count  = var.environment == "production" ? 1 : 0
  bucket = "zorro-prod"

  tags = {
    Name        = "zorro-prod-reports"
    Environment = "production"
  }
}

resource "aws_s3_bucket" "reports_dev" {
  count  = var.environment != "production" ? 1 : 0
  bucket = "zorro-dev"

  tags = {
    Name        = "zorro-dev-reports"
    Environment = "development"
  }
}

# Bucket versioning
resource "aws_s3_bucket_versioning" "reports_versioning" {
  bucket = var.environment == "production" ? aws_s3_bucket.reports_prod[0].id : aws_s3_bucket.reports_dev[0].id

  versioning_configuration {
    status = "Enabled"
  }
}

# Bucket encryption
resource "aws_s3_bucket_server_side_encryption_configuration" "reports_encryption" {
  bucket = var.environment == "production" ? aws_s3_bucket.reports_prod[0].id : aws_s3_bucket.reports_dev[0].id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

# Lifecycle policy to delete old reports after 2 years
resource "aws_s3_bucket_lifecycle_configuration" "reports_lifecycle" {
  bucket = var.environment == "production" ? aws_s3_bucket.reports_prod[0].id : aws_s3_bucket.reports_dev[0].id

  rule {
    id     = "delete-old-reports"
    status = "Enabled"

    filter {
      prefix = "reports/"
    }

    expiration {
      days = 730 # 2 years
    }

    noncurrent_version_expiration {
      noncurrent_days = 30
    }
  }
}

# Block public access
resource "aws_s3_bucket_public_access_block" "reports_public_access" {
  bucket = var.environment == "production" ? aws_s3_bucket.reports_prod[0].id : aws_s3_bucket.reports_dev[0].id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}