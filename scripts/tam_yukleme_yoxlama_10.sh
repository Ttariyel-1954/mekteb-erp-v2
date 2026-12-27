#!/usr/bin/env bash
# Dərs 10 — Real API.
#   bash scripts/tam_yukleme_yoxlama_10.sh --qur
#   bash scripts/tam_yukleme_yoxlama_10.sh --yoxla
set -euo pipefail
ROOT="${HOME}/mekteb-erp"
MODE="${1:---yoxla}"
if [[ "$MODE" != "--qur" && "$MODE" != "--yoxla" ]]; then
  echo "İstifadə: $0 [--qur|--yoxla]"; exit 2
fi
cd "$ROOT" || { echo "❌ Layihə qovluğu tapılmadı: $ROOT"; exit 1; }
if [[ "$MODE" == "--qur" ]]; then ( cd frontend_demo && pnpm install --frozen-lockfile ); fi
exec .venv/bin/python scripts/yoxlama_10.py
