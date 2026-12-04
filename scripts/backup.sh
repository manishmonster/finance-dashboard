#!/usr/bin/env bash
# Dump the production database to backups/ and keep the last 7 days.
# Cron example (daily at 03:00):
#   0 3 * * * /path/to/finance-dashboard/scripts/backup.sh >> /path/to/finance-dashboard/backups/backup.log 2>&1
set -euo pipefail

cd "$(dirname "$0")/.."
mkdir -p backups

stamp=$(date +%F)
docker compose -f docker-compose.prod.yml exec -T db \
  sh -c 'pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB"' | gzip > "backups/finance-$stamp.sql.gz"

find backups -name 'finance-*.sql.gz' -mtime +7 -delete
echo "$(date -Is) backup written: backups/finance-$stamp.sql.gz"
