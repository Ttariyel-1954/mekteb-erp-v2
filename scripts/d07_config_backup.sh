#!/usr/bin/env bash
# Dərs 07 — systemd, Nginx və TLS konfiqlərini ehtiyata yığır.
# İstifadə: bash scripts/d07_config_backup.sh [ad]
set -euo pipefail
cd "$HOME/mekteb-erp"
DATE="${1:-$(date +%Y%m%d-%H%M%S)}"
DEST="$HOME/backups/d07-$DATE"
mkdir -p "$DEST"
sudo cp /etc/systemd/system/mekteb-erp.service "$DEST/"
sudo cp /etc/systemd/system/mekteb.service "$DEST/" 2>/dev/null || true
sudo cp /etc/nginx/sites-available/mekteb-erp "$DEST/"
sudo cp /etc/nginx/sites-available/mekteb "$DEST/" 2>/dev/null || true
sudo cp -a /etc/mekteb-ssl "$DEST/mekteb-ssl"
ls -la "$DEST"
echo "EHTIYAT=$DEST"
