provider "aws" {
  region = var.aws_region
}

resource "aws_s3_bucket" "csv_uploads" {
  bucket = var.bucket_name

  tags = merge(
    {
      Name      = var.bucket_name
      ManagedBy = "terraform"
      Purpose   = "csv-upload-storage"
    },
    var.tags
  )
}

resource "aws_s3_bucket_public_access_block" "csv_uploads" {
  bucket = aws_s3_bucket.csv_uploads.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_server_side_encryption_configuration" "csv_uploads" {
  bucket = aws_s3_bucket.csv_uploads.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_s3_bucket_versioning" "csv_uploads" {
  bucket = aws_s3_bucket.csv_uploads.id

  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_lifecycle_configuration" "csv_uploads" {
  bucket = aws_s3_bucket.csv_uploads.id

  rule {
    id     = "transition-csv-uploads-to-glacier"
    status = "Enabled"

    filter {
      prefix = "csv-uploads/"
    }

    transition {
      days          = var.glacier_transition_days
      storage_class = "GLACIER_IR"
    }

    noncurrent_version_expiration {
      noncurrent_days = var.expire_noncurrent_versions_days
    }
  }

  depends_on = [aws_s3_bucket_versioning.csv_uploads]
}

