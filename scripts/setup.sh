#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
command -v docker >/dev/null || { echo "Docker is required" >&2; exit 1; }
docker compose up -d --build
echo "DevOpsHub core profile is starting."
echo "Portal: http://localhost:8080"
