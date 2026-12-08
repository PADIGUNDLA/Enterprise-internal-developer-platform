#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
kubectl get namespace devopshub >/dev/null 2>&1 || { echo "Kubernetes cluster/context is unavailable" >&2; exit 1; }
kubectl diff -f platform/kubernetes/namespace.yaml -f platform/kubernetes/quota.yaml -f platform/kubernetes/network-policy.yaml
