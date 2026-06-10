locals {
  values_path = coalesce(var.values_file, "${path.module}/../01-k8s-cluster/values/${var.env}.yaml")
  values      = yamldecode(file(local.values_path))

  cluster_name = local.values.clusterName
  region       = local.values.region
  vpc_id       = local.values.network.vpcID

  cluster_name_parts = split(".", local.cluster_name)
  derived_zone_name  = join(".", slice(local.cluster_name_parts, 1, length(local.cluster_name_parts)))
  hosted_zone_name   = trimsuffix(var.hosted_zone_name != "" ? var.hosted_zone_name : local.derived_zone_name, ".")
}

provider "aws" {
  region = local.region
}

resource "aws_route53_zone" "kops_private" {
  name          = local.hosted_zone_name
  comment       = "Private DNS zone for kops cluster ${local.cluster_name}"
  force_destroy = var.force_destroy

  vpc {
    vpc_id     = local.vpc_id
    vpc_region = local.region
  }

  tags = merge(
    {
      Name        = local.hosted_zone_name
      Environment = var.env
      ManagedBy   = "terraform"
      Purpose     = "kops-private-dns"
    },
    var.tags
  )
}
