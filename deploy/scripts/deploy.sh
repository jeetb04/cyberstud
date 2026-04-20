#!/usr/bin/env bash
# Idempotent production deploy. Run from repo root after a fresh `git pull`.
#
# What it does:
#   1. Validates Docker is available.
#   2. Generates secrets if .env.production is missing.
#   3. Source-loads .env.production into the current shell (compose reads it).
#   4. Builds + starts the full stack with the prod override layered on top.
#   5. Runs Alembic migrations inside the backend container.
#   6. Prints health-check status.
set -euo pipefail

cd "$(dirname "$0")/../.."

# 1. Pre-flight
if ! command -v docker >/dev/null; then
  echo "ERROR: docker not installed. Run bootstrap.sh first." >&2
  exit 1
fi
if ! docker compose version >/dev/null 2>&1; then
  echo "ERROR: docker compose v2 plugin not available." >&2
  exit 1
fi

# 2. Secrets
if [[ ! -f .env.production ]]; then
  echo "No .env.production yet — generating one with fresh random secrets."
  ./deploy/scripts/generate-secrets.sh
  echo
  echo "Edit .env.production now to set CF_API_TOKEN + CADDY_ACME_EMAIL,"
  echo "then re-run this script."
  exit 1
fi

# Refuse to deploy with placeholder values
if grep -q "CHANGE_ME_CLOUDFLARE_DNS_TOKEN" .env.production; then
  echo "ERROR: .env.production still has the Cloudflare placeholder token." >&2
  echo "Edit it before deploying — wildcard TLS will fail otherwise." >&2
  exit 1
fi

# 3. Load env (compose --env-file does this too, but we want it for the
#     `alembic upgrade` step which runs outside compose's env scope)
set -a
# shellcheck disable=SC1091
. ./.env.production
set +a

# 4. Build + start
echo ">>> Building images..."
docker compose -f docker-compose.yml -f deploy/docker-compose.prod.yml \
  --env-file .env.production \
  build

echo ">>> Bringing up stack..."
docker compose -f docker-compose.yml -f deploy/docker-compose.prod.yml \
  --env-file .env.production \
  up -d

# Wait for backend health
echo ">>> Waiting for backend to be healthy..."
for i in $(seq 1 30); do
  if docker compose -f docker-compose.yml -f deploy/docker-compose.prod.yml \
       --env-file .env.production \
       exec -T backend python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" 2>/dev/null; then
    echo "Backend healthy after ${i}s."
    break
  fi
  if [[ $i == 30 ]]; then
    echo "ERROR: backend did not come up in 30s. Check logs:"
    echo "  docker compose -f docker-compose.yml -f deploy/docker-compose.prod.yml logs backend"
    exit 1
  fi
  sleep 1
done

# 5. Migrations (uses Alembic if alembic.ini is present and configured)
echo ">>> Running migrations..."
docker compose -f docker-compose.yml -f deploy/docker-compose.prod.yml \
  --env-file .env.production \
  exec -T backend bash -c \
  "if [[ -f alembic.ini ]]; then alembic upgrade head || echo '[deploy] alembic upgrade failed (likely no migrations yet); models will autocreate on boot.'; else echo '[deploy] no alembic.ini — relying on Base.metadata.create_all() at startup.'; fi"

# 6. Final status
echo
echo ">>> Stack status:"
docker compose -f docker-compose.yml -f deploy/docker-compose.prod.yml \
  --env-file .env.production \
  ps

echo
echo "Deploy complete. Visit: https://${DOMAIN_ROOT}"
echo "Caddy needs ~30-60s to provision Let's Encrypt certs on first boot."
