# Implementation Plan

## Phase 1 — Architecture and structure
- [x] Inspect workspace
- [x] Define architecture and runtime profiles
- [ ] Document implementation status

## Phase 2 — Portal and microservices
- FastAPI portal with service catalog, scaffolding, security, incidents, and FinOps APIs
- Catalog and order microservices with health, metrics, logs, request IDs, and tracing hooks
- Focused unit and integration tests

## Phase 3 — Docker local startup
- Dockerfiles and Compose core profile
- Idempotent setup and teardown scripts

## Phase 4 — Kubernetes and GitOps
- k3d cluster, Helm charts, namespace quota, network policy, and Argo CD application

## Phase 5 — CI/CD
- GitHub Actions and optional Jenkins pipeline

## Phase 6 — DevSecOps
- Trivy, Gitleaks, Checkov, and dependency scan procedures

## Phase 7 — Observability and incidents
- Prometheus, Grafana, Loki, OTEL, Jaeger, Alertmanager, runbooks

## Phase 8 — Automation and FinOps
- Terraform local provider, Ansible localhost automation, cost calculator

## Phase 9 — Documentation and validation
- [x] Complete README, API examples, troubleshooting, tests, and documentation consistency
- [x] Run Python compilation and pytest
- [x] Run Helm lint
- [x] Run Terraform format/init/validate
- [ ] Build and run Docker Compose while Docker Desktop daemon is unavailable
- [ ] Execute k3d and Argo CD with optional tools
