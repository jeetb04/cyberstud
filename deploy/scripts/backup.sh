#!/bin/sh
# Postgres backup script. Run inside the `backup` sidecar container.
# Usage (from host, via cron):
#   docker compose -f docker-compose.yml -f deploy/docker-compose.prod.yml \
#       --env-file .env.production exec -T backup /usr/local/bin/backup.sh
set -eu

BACKUP_DIR="/backups"
RETENTION_DAYS="${BACKUP_RETENTION_DAYS:-14}"
TS="$(date -u +%Y%m%dT%H%M%SZ)"
OUT="${BACKUP_DIR}/cybershishya-${TS}.sql.gz"

mkdir -p "$BACKUP_DIR"

echo "[backup] dumping to ${OUT} ..."
pg_dump --no-owner --no-acl --clean --if-exists \
  | gzip -9 > "$OUT"

# Verify the dump is non-trivial
if [ ! -s "$OUT" ]; then
  echo "[backup] ERROR: dump file is empty"
  rm -f "$OUT"
  exit 1
fi

SIZE=$(wc -c < "$OUT")
echo "[backup] OK: ${OUT} (${SIZE} bytes)"

# Rotate: delete files older than retention window
find "$BACKUP_DIR" -maxdepth 1 -name "cybershishya-*.sql.gz" -type f \
  -mtime +"${RETENTION_DAYS}" -delete -print

# Optional S3 upload
if [ -n "${S3_BUCKET:-}" ]; then
  if command -v aws >/dev/null 2>&1; then
    echo "[backup] uploading to s3://${S3_BUCKET}/"
    aws s3 cp "$OUT" "s3://${S3_BUCKET}/$(basename "$OUT")"
  else
    echo "[backup] S3_BUCKET set but aws CLI not present in container; skipping upload."
  fi
fi
