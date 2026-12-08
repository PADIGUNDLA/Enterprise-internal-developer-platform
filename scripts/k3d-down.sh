#!/usr/bin/env bash
set -euo pipefail
if k3d cluster list 2>/dev/null | grep -q '^devopshub '; then
  k3d cluster delete devopshub
fi
