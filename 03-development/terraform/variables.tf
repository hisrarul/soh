variable "aws_region" {
  description = "AWS region for the S3 bucket."
  type        = string
  default     = "us-east-1"
}

variable "bucket_name" {
  description = "Name of the S3 bucket used for processed CSV uploads."
  type        = string
}

variable "glacier_transition_days" {
  description = "Number of days before uploaded CSV files transition to Glacier Instant Retrieval."
  type        = number
  default     = 30
}

variable "expire_noncurrent_versions_days" {
  description = "Number of days before noncurrent object versions expire."
  type        = number
  default     = 90
}

variable "tags" {
  description = "Tags applied to S3 resources."
  type        = map(string)
  default     = {}
}

