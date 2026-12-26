#!/usr/bin/env bash
# Dərs 07 — VM-ə deploy (systemd, Nginx, HTTPS) yoxlaması.
#   bash scripts/tam_yukleme_yoxlama_07.sh --qur
#   bash scripts/tam_yukleme_yoxlama_07.sh --yoxla
set -euo pipefail
ROOT="${HOME}/mekteb-erp"
MODE="${1:---yoxla}"
if [[ "$MODE" != "--qur" && "$MODE" != "--yoxla" ]]; then
  echo "İstifadə: $0 [--qur|--yoxla]"; exit 2
fi
cd "$ROOT" || { echo "❌ Layihə qovluğu tapılmadı: $ROOT"; exit 1; }
if [[ "$MODE" == "--qur" ]]; then
  .venv/bin/python -m pip install -r requirements.txt
  .venv/bin/python -m pip check
fi
exec .venv/bin/python scripts/yoxlama_07.py
