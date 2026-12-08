#!/usr/bin/env bash
set -euo pipefail
kubectl apply -f platform/kubernetes/namespace.yaml
kubectl apply -f platform/kubernetes/quota.yaml
kubectl apply -f platform/kubernetes/network-policy.yaml
