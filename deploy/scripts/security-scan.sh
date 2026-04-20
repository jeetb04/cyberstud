#!/usr/bin/env bash
# Run the security scanner pipeline. Used in CI / pre-release.
# Exits non-zero on findings.
set -euo pipefail

cd "$(dirname "$0")/../../backend"

echo "==> pip-audit (known CVEs in installed deps)"
pip-audit --requirement requirements.txt --strict --progress-spinner off

echo "==> bandit (static security scan of backend code)"
bandit -r app/ -ll -ii -c .bandit

echo "==> pytest with security regression tests"
python -m pytest tests/ -v --tb=short

echo "OK: all security checks passed."
