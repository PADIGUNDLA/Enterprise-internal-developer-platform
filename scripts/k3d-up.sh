#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
command -v k3d >/dev/null || { echo "k3d is required" >&2; exit 1; }
command -v kubectl >/dev/null || { echo "kubectl is required" >&2; exit 1; }
command -v helm >/dev/null || { echo "helm is required" >&2; exit 1; }
if ! k3d cluster list | grep -q '^devopshub '; then
  k3d cluster create devopshub --servers 1 --agents 1 --port "8080:80@loadbalancer"
fi
kubectl apply -f platform/kubernetes/namespace.yaml
kubectl apply -f platform/kubernetes/quota.yaml
kubectl apply -f platform/kubernetes/network-policy.yaml
helm upgrade --install devopshub-portal platform/helm/portal -n devopshub -f platform/helm/portal/values.yaml
helm upgrade --install catalog-service platform/helm/catalog-service -n devopshub -f platform/helm/catalog-service/values.yaml
helm upgrade --install order-service platform/helm/order-service -n devopshub -f platform/helm/order-service/values.yaml
kubectl rollout status deployment/devopshub-portal -n devopshub --timeout=120s
