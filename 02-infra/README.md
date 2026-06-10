# 02-infra - Nginx and Web App

This assessment deploys Nginx and a small web application in the same pod. Nginx
serves public assets and proxies dynamic requests to the app container over
`localhost`.

## Requirement Mapping

| Requirement | Implementation |
|---|---|
| Nginx and web application in the same pod | `helm/nginx-web-app/templates/deployment.yaml` defines both containers in one Deployment |
| Shared public files without NFS | `public-files` is a ConfigMap-backed volume mounted by both containers |
| Expose application with a Service | `helm/nginx-web-app/templates/service.yaml` |
| Auto scaling for deployment | `helm/nginx-web-app/templates/hpa.yaml` |
| Basic config management with Ansible | `ansible/render-values.yaml` renders environment Helm values |
| Helm rendering for reusable environments | `helm/nginx-web-app` chart with `environments/prod/values.yaml` |

The original raw Kubernetes manifests remain in `k8s/` for reference, but the
recommended reusable path is Ansible plus Helm.

## Architecture

```text
client -> Service -> nginx:80 -> localhost:3000 web-app
                         |
                         +-> /public/* from shared ConfigMap volume
```

The app container mounts public files at `/app/public`. Nginx mounts the same
public files at `/usr/share/nginx/html/public` and serves them directly.
Application code is mounted separately so Nginx does not expose `server.js`.

## Render Config With Ansible

```bash
cd 02-infra/ansible
ansible-playbook -i inventory.ini render-values.yaml
```

This writes:

```text
02-infra/environments/prod/values.yaml
```

## Render Kubernetes Objects With Helm

```bash
helm template nginx-web-app 02-infra/helm/nginx-web-app \
  -f 02-infra/environments/prod/values.yaml
```

## Deploy

```bash
helm upgrade --install nginx-web-app 02-infra/helm/nginx-web-app \
  -f 02-infra/environments/prod/values.yaml
```

## Verify

```bash
kubectl -n infra-assessment get deploy,po,svc,hpa
kubectl -n infra-assessment port-forward svc/nginx-web-app 8080:80
```

Open:

```text
http://localhost:8080
http://localhost:8080/public/css/site.css
```

## Kustomize Reference

The static manifest version can still be rendered with:

```bash
kubectl kustomize 02-infra/k8s
```

