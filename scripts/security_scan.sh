#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
echo "Running local static security checks..."
if command -v gitleaks >/dev/null; then gitleaks detect --source . --no-banner; else echo "SKIP gitleaks not installed"; fi
if command -v trivy >/dev/null; then trivy fs --severity CRITICAL,HIGH --exit-code 1 .; else echo "SKIP trivy not installed"; fi
if command -v checkov >/dev/null; then checkov -d platform infrastructure --quiet; else echo "SKIP checkov not installed"; fi
