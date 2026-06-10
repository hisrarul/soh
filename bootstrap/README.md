# Bootstrap

Terraform resources that must exist before creating the kops cluster.

## Private Hosted Zone

The cluster template uses:

```yaml
topology:
  dns:
    type: Private
```

For private DNS, kops needs a Route53 private hosted zone associated with the
cluster VPC. This Terraform reads `clusterName`, `region`, and `network.vpcID`
from the selected values file and creates the hosted zone.

```bash
cd bootstrap
terraform init
terraform plan
terraform apply
```

By default, the hosted zone name is derived from the cluster name by removing
the first label:

```text
k8s-prod.us-east-1.k8s.local.internal -> us-east-1.k8s.local.internal
```

To use a different values file:

```bash
terraform plan -var='env=us-east-1-prod'
```

To override the hosted zone name:

```bash
terraform plan -var='hosted_zone_name=k8s.local.internal'
```

If the hosted zone already exists, import it first:

```bash
terraform import aws_route53_zone.kops_private <hosted-zone-id>
terraform plan
```

Copy `terraform.tfvars.example` to `terraform.tfvars` if you want to keep local
overrides for the assessment environment.
