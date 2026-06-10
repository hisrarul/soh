# soh
An assignment of G42. **Each assessment have been tested throughly on AWS cloud. Let me know if you have any questions.**

## Assessments

- [K8s Cluster](#k8s-cluster)
- [Infra](#infra)
- [Development](#development)

## K8s Cluster

Not expecting to have running cluster.

- We are asking you to create Kubernetes cluster creation config for kops which has multiple ig, mixed instance group
and lifecycle (spot and ondemand).
- Have cluster autoscaler for all instance groups

Note: use the **make** CLI.

Refer to [01-k8s-cluster/README.md](01-k8s-cluster/README.md) for all steps.

## Infra

- Create deployment which contains Nginx and below web application running (within same pod) and sharing public
files (css, js etc) through shared storage (not nfs).
- Expose application with creating service object.
- Implement auto scaling for deployment.
- Implementing/using basic configuration management with Ansible (to have application configs in Ansible)
- Use helm to render Kubernetes objects for re-using while creating new environments

Refer to [02-infra/README.md](02-infra/README.md) for all steps.

## Development

- Develop a basic web application (using Python, Node.js or Go) to parse and process CSV files like attached format.
When processing file you can just print content of the lines to browser.
- Web application should have a basic interface to upload CSV and show previously processed files.
- Once CSV file processed upload it to the s3 storage.
- Waiting you to implement s3 glacier transition on s3 config.

Refer to [03-development/README.md](03-development/README.md) for all detailed steps.