output "bucket_name" {
  description = "S3 bucket name for CSV uploads."
  value       = aws_s3_bucket.csv_uploads.bucket
}

output "bucket_arn" {
  description = "S3 bucket ARN."
  value       = aws_s3_bucket.csv_uploads.arn
}

output "csv_prefix" {
  description = "Prefix used by the web app for uploaded CSV files."
  value       = "csv-uploads/"
}

