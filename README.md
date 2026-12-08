# DevOpsHub - Enterprise Internal Developer Platform

**A local-first, production-inspired platform for developer self-service, CI/CD, GitOps,
DevSecOps, observability, incident response and transparent FinOps.**

[![CI](https://img.shields.io/github/actions/workflow/status/PADIGUNDLA/enterprise-internal-developer-platform/ci.yml?branch=main&label=CI)](https://github.com/PADIGUNDLA/enterprise-internal-developer-platform/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Docker](https://img.shields.io/badge/Docker-Local--First-2496ED)](https://www.docker.com/)
[![Kubernetes](https://img.shields.io/badge/Kubernetes-k3d-326CE5)](https://k3d.io/)

> **Status:** the core Docker profile and application tests are implemented and have been
> executed locally. Kubernetes, Argo CD, monitoring, security scanners and Terraform resources
> are implementation/configuration assets; availability depends on the corresponding local tools.

## Table of Contents

- [Problem and Objectives](#problem-and-objectives)
- [Architecture](#architecture)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Developer Portal](#developer-portal)
- [Microservices](#microservices)
- [CI/CD and GitOps](#cicd-and-gitops)
- [DevSecOps](#devsecops)
- [Kubernetes and Deployment](#kubernetes-and-deployment)
- [Observability](#observability)
- [Incident Management](#incident-management)
- [FinOps](#finops)
- [API Examples](#api-examples)
- [Validation and Troubleshooting](#validation-and-troubleshooting)
- [Interview Preparation](#interview-preparation)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License](#license)

## Problem and Objectives

Platform teams often manage disconnected templates, pipelines, deployments, security scans,
telemetry and incident records. DevOpsHub demonstrates one cohesive local workflow that reduces
environment setup friction and makes delivery, risk and operations evidence visible.

Primary objectives:

- standard service registration and FastAPI scaffolding
- health, readiness and metrics for services
- repeatable Docker and Kubernetes environments
- policy and quality gates for CI
- explicit drift detection and recovery
- metrics, logs, traces and incident timestamps
- hypothetical FinOps estimates with clear disclaimers

## Architecture

```mermaid
flowchart LR
  Developer[Developer] --> Portal[FastAPI Developer Portal]
  Portal --> Catalog[Catalog Service]
  Portal --> Order[Order Service]
  Portal --> State[(SQLite)]
  Catalog --> OTEL[OTEL Collector]
  Order --> OTEL
  OTEL --> Jaeger[Jaeger]
  OTEL --> Prometheus[Prometheus]
  Prometheus --> Grafana[Grafana]
  Loki[Loki] --> Grafana
  Git[GitHub Repository] --> Actions[GitHub Actions]
  Actions --> Registry[Local Image Import]
  Git --> ArgoCD[Argo CD]
  ArgoCD --> K3D[k3d Cluster]
  Helm[Helm Charts] --> K3D
```

## Technology Stack

| Tool | Purpose |
|---|---|
| Linux / Bash / PowerShell | Portable setup and automation |
| Python 3.12+ / FastAPI | Portal and microservices |
| SQLite | Zero-infrastructure local state |
| PostgreSQL | Optional production-like data target; not required for core |
| Docker / Compose | Reproducible core profile |
| k3d / Kubernetes | Local cluster and workload orchestration |
| Helm | Reusable environment-specific deployment |
| Argo CD | Declarative GitOps synchronization |
| GitHub Actions | Automated test and build quality gates |
| Jenkins | Optional pipeline equivalent |
| Trivy / Gitleaks / Checkov | Image, secret and IaC scanning |
| Prometheus / Grafana / Loki | Metrics, dashboards and logs |
| OpenTelemetry / Jaeger | Distributed tracing |
| Terraform | Local-provider infrastructure demonstration |
| Ansible | Local host validation |

## Project Structure

```text
portal/                 FastAPI portal, UI and APIs
services/               Catalog and order microservices
templates/              Safe application scaffolding templates
infrastructure/terraform/ Local Terraform provider example
automation/ansible/     Local environment validation
platform/kubernetes/    Namespace, quotas and network policy
platform/helm/          Helm charts and environment values
platform/argocd/        Argo CD application
platform/observability/ Prometheus and alert configuration
security/               Security lab isolation
ci/                     Optional Jenkins pipeline
scripts/                Setup, deployment and estimation utilities
tests/                  Portal integration/unit tests
docs/runbooks/          Operational recovery procedures
.github/workflows/      GitHub Actions
screenshots/            Captured UI screenshots (currently placeholders)
```

## Prerequisites

- Windows 11 + WSL2 Ubuntu or Linux
- Docker Desktop or Docker Engine
- Python 3.12+
- Optional: k3d, kubectl, Helm
- Optional: Terraform, Ansible, Trivy, Gitleaks, Checkov

## Quick Start

### Windows PowerShell

```powershell
cd C:\Users\padig\Downloads\DEVOPSHUB
powershell -ExecutionPolicy Bypass -File scripts/setup.ps1
```

### Linux / WSL2

```bash
cd /path/to/DEVOPSHUB
./scripts/setup.sh
```

Open <http://localhost:8080>. Health endpoints:

- portal: `http://localhost:8080/health`
- catalog: `http://localhost:8081/ready`
- order: `http://localhost:8082/ready`

Stop the core profile:

```bash
docker compose down -v
```

### Make Targets

```bash
make setup
make test
make lint
make build
make status
make logs
make scan
make deploy
make teardown
make validate
```

## Developer Portal

The portal exposes service catalog, service registration, application scaffolding, incidents,
security results, MTTR and hypothetical FinOps APIs. The UI is role-aware only by presentation;
it does not implement enterprise authentication.

Scaffolding writes under `generated/<validated-name>/` and rejects names that do not match the
safe service-name pattern.

## Microservices

Each service provides:

- `/health`
- `/ready`
- `/metrics`
- JSON structured request logs
- `x-request-id` response headers
- controlled metrics and latency instrumentation

Catalog adds `/api/products`. Order adds validated `POST /api/orders` and in-memory order lookup.
The catalog `/dev/fail` endpoint raises only when `DEV_MODE=true`.

## CI/CD and GitOps

```mermaid
sequenceDiagram
  participant Developer
  participant GitHub
  participant CI as GitHub Actions
  participant K3D
  participant Argo as Argo CD
  Developer->>GitHub: Push/PR
  GitHub->>CI: Trigger
  CI->>CI: Compile, test, validate docs
  CI->>CI: Build local Docker images
  Developer->>GitHub: Merge reviewed manifests
  Argo->>GitHub: Read desired state
  Argo->>K3D: Sync Helm/Kubernetes resources
```

Run local tests with `python -m pytest -q`. GitHub Actions is optional and is not a paid requirement.
The Jenkinsfile demonstrates equivalent stages but is not a running Jenkins setup.

## DevSecOps

Install optional tools and run:

```bash
bash scripts/security_scan.sh
trivy fs --severity CRITICAL,HIGH .
gitleaks detect --source . --no-banner
checkov -d platform infrastructure --quiet
```

Critical findings should block release in a CI environment. Tool absence is reported as a skip,
not a successful security result.

## Kubernetes and Deployment

Create a local cluster:

```bash
bash scripts/k3d-up.sh
kubectl get pods -n devopshub
helm list -n devopshub
```

Import locally built images into k3d before rollout:

```bash
docker build -t devopshub/portal:local -f portal/Dockerfile .
docker build -t devopshub/catalog-service:local services/catalog-service
k3d image import devopshub/portal:local devopshub/catalog-service:local -c devopshub
```

Environment values:

```bash
helm upgrade --install catalog-service platform/helm/catalog-service \
  -n devopshub -f platform/helm/catalog-service/values-development.yaml
helm upgrade --install catalog-service platform/helm/catalog-service \
  -n devopshub -f platform/helm/catalog-service/values-staging.yaml
```

Detect and recover configuration drift:

```bash
bash scripts/drift-check.sh
bash scripts/drift-recover.sh
```

Rollback:

```bash
helm history catalog-service -n devopshub
helm rollback catalog-service <revision> -n devopshub
kubectl rollout status deployment/catalog-service -n devopshub
```

## Observability

Start the optional stack:

```bash
docker compose -f docker-compose.yml -f docker-compose.observability.yml up -d
```

Endpoints:

- Prometheus: <http://localhost:9090>
- Grafana: <http://localhost:3000>
- Loki: <http://localhost:3100>
- Jaeger: <http://localhost:16686>
- Alertmanager: <http://localhost:9093>

Dashboards should be interpreted as targets, not fabricated captured metrics.

## Incident Management

Create an incident:

```bash
curl -X POST http://localhost:8080/api/incidents \
  -H "Content-Type: application/json" \
  -d '{"title":"Catalog degraded","severity":"high","affected_service":"catalog-service"}'
```

Resolve it with `PATCH /api/incidents/{id}` and read MTTR from actual timestamps:

```bash
curl http://localhost:8080/api/incidents/mttr
```

Runbooks are in [docs/runbooks/](docs/runbooks/).

## FinOps

Get a hypothetical estimate:

```bash
python scripts/finops_estimate.py --cpu 0.5 --memory-gb 0.5
curl "http://localhost:8080/api/finops/estimate?cpu=0.5&memory_gb=0.5"
```

These values are estimates, not invoices or measured cloud spend.
No unused/over-provisioned claims are made unless Kubernetes metrics support them.

## API Examples

Register a service:

```bash
curl -X POST http://localhost:8080/api/services \
  -H "Content-Type: application/json" \
  -d '{"name":"payments-service","owner":"commerce","repository":"local/payments","tier":"tier-2","description":"Payments API"}'
```

Expected response:

```json
{"id":"<uuid>","name":"payments-service","status":"registered"}
```

Create an order:

```bash
curl -X POST http://localhost:8082/api/orders \
  -H "Content-Type: application/json" \
  -d '{"product_id":"p-100","quantity":2}'
```

## Validation and Troubleshooting

| Problem | Check |
|---|---|
| Port conflict | Change compose host ports in `docker-compose.yml` |
| Container not healthy | Run `docker compose logs <service>` |
| k3d image missing | Import the `:local` image with `k3d image import` |
| Helm template failure | Run `helm lint <chart>` |
| Test import collision | Tests use isolated module loading; rerun from project root |
| Terraform not installed | Optional; core profile does not require it |

Run:

```bash
python -m compileall -q portal services tests
python -m pytest -q
python scripts/docs_check.py
terraform -chdir=infrastructure/terraform fmt -check
ansible-playbook -i automation/ansible/inventory.ini automation/ansible/playbook.yml --syntax-check
```

## Interview Preparation

<details><summary><strong>Architecture explanation</strong></summary>

Start with the developer-facing portal and REST APIs, then explain the Docker core profile,
separation of catalog/order workloads, Kubernetes resource controls, declarative GitOps,
quality gates, telemetry and incident records. Explicitly distinguish implemented behavior,
local examples and optional integrations.

</details>

<details><summary><strong>30 technical questions and answers</strong></summary>

1. **Why FastAPI?** Fast startup, async support and automatic OpenAPI validation.
2. **Why k3d?** Lightweight Kubernetes for a laptop.
3. **Why SQLite locally?** Zero paid infrastructure and simple core setup.
4. **Why Helm?** Parameterized repeatable Kubernetes resources.
5. **Why Argo CD?** Declarative desired-state reconciliation.
6. **What is readiness?** Whether traffic should reach a service.
7. **What is liveness?** Whether the process should be restarted.
8. **How are metrics exposed?** Prometheus text format at `/metrics`.
9. **What is MTTR?** Mean resolved-duration from incident timestamps.
10. **Why resource requests/limits?** Scheduler placement and runtime boundaries.
11. **What is configuration drift?** Runtime state diverging from desired Git state.
12. **How is drift recovered?** Apply or self-heal desired Kubernetes resources.
13. **How are secrets handled?** Environment variables/Kubernetes templates; never commit real values.
14. **Why network policy?** Default-deny ingress reduces lateral access.
15. **Why non-root containers?** Limit impact of container compromise.
16. **Why Trivy?** Vulnerable package/image finding.
17. **Why Gitleaks?** Detect committed secret patterns.
18. **Why Checkov?** Policy scan infrastructure templates.
19. **Why local Terraform?** Demonstrate IaC without cloud dependencies.
20. **Why Ansible?** Repeatable host validation and setup tasks.
21. **What is GitOps?** Git is the desired-state source for deployment.
22. **What is a quality gate?** An automated failure threshold.
23. **Why request IDs?** Trace and correlate a request across services.
24. **Why structured logs?** Machine-readable operational evidence.
25. **What is OpenTelemetry?** Vendor-neutral telemetry instrumentation.
26. **Why Alertmanager?** Alert grouping and local routing.
27. **What is a rollback?** Return to a known Helm revision.
28. **Why separate values?** Environment-specific replicas and policies.
29. **What is FinOps?** Cost-awareness and governance, with transparent assumptions.
30. **What is not yet enterprise-authenticated?** Role UI is local presentation; no real identity provider.

</details>

<details><summary><strong>15 scenario-based DevOps questions</strong></summary>

1. **Pod crash loop:** inspect logs/events, readiness, resource limits and last release.
2. **Deployment health fails:** verify probes, image and config; roll back if needed.
3. **Git drift:** run `kubectl diff`, apply desired state and inspect reconciliation.
4. **High latency:** examine metrics, traces and pod saturation.
5. **High memory:** compare actual metrics with limits; scale or fix a leak.
6. **Secret leak:** rotate immediately, remove history, add Gitleaks gate.
7. **Critical Trivy result:** block release and pin/update dependency.
8. **Port conflict:** identify and change host port mapping.
9. **Unhealthy cluster node:** cordon/inspect workload placement.
10. **CI passes but production fails:** compare environment values and release artifacts.
11. **Argo out of sync:** inspect sync status and desired Git state.
12. **Alert flood:** tune thresholds and add route grouping.
13. **Disk pressure:** inspect Docker volumes and clean only known generated data.
14. **Invalid Helm chart:** run lint/template and fix schema or indentation.
15. **MTTR dispute:** use actual recorded opened/resolved timestamps only.

</details>

<details><summary><strong>10 troubleshooting scenarios</strong></summary>

1. Docker daemon unavailable.
2. k3d cluster cannot start due to port 8080.
3. Docker image cannot run in restricted pod security.
4. Service readiness endpoint returns 503.
5. Prometheus cannot reach Compose service names.
6. Grafana dashboard is empty.
7. Terraform local provider cannot write marker.
8. Jenkins cannot find Python dependencies.
9. GitHub Action cache misses.
10. Helm staging values unexpectedly change replica count.

</details>

## Screenshots

Screenshots are not yet captured. The `screenshots/` directory is reserved for real images.
No placeholder screenshot is currently presented as a working demo.

## Roadmap

- [ ] OpenTelemetry collector configuration
- [ ] Grafana dashboard JSON
- [ ] PostgreSQL-backed portal storage
- [ ] Real local OIDC or role enforcement
- [ ] Continuous drift jobs
- [ ] Scan report publication

## Contributing

Use small focused changes, run `make validate`, document commands, avoid secrets and keep
optional integrations clearly labeled. Open a pull request with test evidence.

## License

MIT. See [LICENSE](LICENSE).

## Acknowledgements

FastAPI, Docker, Kubernetes, k3d, Helm, Argo CD, Prometheus, Grafana, Loki, Jaeger,
OpenTelemetry, Trivy, Gitleaks, Checkov, Terraform and Ansible communities.
