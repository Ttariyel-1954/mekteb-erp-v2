#!/usr/bin/env bash
# Dərs 07 — DB ehtiyatı. PGPASSWORD .env-dəki DB_PASSWORD-dan götürülür.
set -euo pipefail
cd "$HOME/mekteb-erp"
DATE=$(date +%Y%m%d-%H%M%S)
DEST="$HOME/backups/d07-$DATE"
mkdir -p "$DEST"
export PGPASSWORD="$(sed -n 's/^DB_PASSWORD=//p' .env)"
pg_dump -h 127.0.0.1 -U mekteb_app -d mekteb_erp --format=custom -f "$DEST/mekteb_erp.dump"
unset PGPASSWORD
ls -lh "$DEST/mekteb_erp.dump"
pg_restore --list "$DEST/mekteb_erp.dump" | head -5
echo "DUMP=$DEST/mekteb_erp.dump"
