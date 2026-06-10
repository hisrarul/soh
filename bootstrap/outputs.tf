output "hosted_zone_id" {
  description = "Route53 private hosted zone ID."
  value       = aws_route53_zone.kops_private.zone_id
}

output "hosted_zone_name" {
  description = "Route53 private hosted zone name."
  value       = aws_route53_zone.kops_private.name
}

output "cluster_name" {
  description = "kops cluster name read from the values file."
  value       = local.cluster_name
}

output "vpc_id" {
  description = "VPC associated with the private hosted zone."
  value       = local.vpc_id
}
