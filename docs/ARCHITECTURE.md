# DevOpsHub Architecture

## Scope

DevOpsHub is a local-first Internal Developer Platform (IDP). It provides a developer portal,
two FastAPI microservices, a Docker Compose core profile, optional k3d/Kubernetes deployment,
GitOps, DevSecOps, observability, incident tracking, and transparent local FinOps estimates.

## Logical Architecture

```mermaid
flowchart LR
    Developer[Developer] --> Portal[FastAPI Developer Portal]
    Portal --> Catalog[Catalog Service]
    Portal --> Order[Order Service]
    Portal --> SQLite[(SQLite State)]
    Catalog --> OTEL[OpenTelemetry Collector]
    Order --> OTEL
    OTEL --> Jaeger[Jaeger]
    OTEL --> Prometheus[Prometheus]
    Prometheus --> Grafana[Grafana]
    Loki[Loki] --> Grafana
    Kubernetes[k3d / Kubernetes] --> Helm[Helm Charts]
    GitHub[Git Repository] --> Actions[GitHub Actions]
    GitHub --> ArgoCD[Argo CD]
    ArgoCD --> Kubernetes
```

## Runtime Profiles

- **Core:** FastAPI portal, catalog service, order service, optional PostgreSQL-compatible state
- **Kubernetes:** k3d, Helm, Argo CD, resource quotas and network policies
- **Observability:** Prometheus, Grafana, Loki, OpenTelemetry Collector, Jaeger, Alertmanager

The core profile uses SQLite for convenient local operation. PostgreSQL configuration is
included for production-like documentation and migration but is not required for quick start.

## Security Boundaries

The portal does not implement enterprise authentication. It provides role-aware presentation
only and must not be exposed to untrusted networks. Failure simulation endpoints are enabled
only when `DEV_MODE=true`. Secrets are supplied by environment variables or Kubernetes Secret
templates; no real credentials are committed.
