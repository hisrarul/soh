variable "env" {
  description = "Environment values file name without .yaml."
  type        = string
  default     = "us-east-1-prod"
}

variable "values_file" {
  description = "Path to the kops values file."
  type        = string
  default     = null
}

variable "hosted_zone_name" {
  description = "Private hosted zone name. If empty, it is derived from clusterName by removing the first label."
  type        = string
  default     = ""
}

variable "force_destroy" {
  description = "Whether Terraform can delete the hosted zone even when records exist."
  type        = bool
  default     = false
}

variable "tags" {
  description = "Tags applied to the private hosted zone."
  type        = map(string)
  default     = {}
}

