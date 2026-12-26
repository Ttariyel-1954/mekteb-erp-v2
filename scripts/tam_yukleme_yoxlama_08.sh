#!/usr/bin/env bash
# Dərs 08 — Təhvil və bərpa.
#   bash scripts/tam_yukleme_yoxlama_08.sh --qur
#   bash scripts/tam_yukleme_yoxlama_08.sh --yoxla
set -euo pipefail
ROOT="${HOME}/mekteb-erp"
MODE="${1:---yoxla}"
if [[ "$MODE" != "--qur" && "$MODE" != "--yoxla" ]]; then
  echo "İstifadə: $0 [--qur|--yoxla]"; exit 2
fi
cd "$ROOT" || { echo "❌ Layihə qovluğu tapılmadı: $ROOT"; exit 1; }
if [[ ! -x .venv/bin/python ]]; then echo "❌ .venv yoxdur"; exit 1; fi
if [[ "$MODE" == "--qur" ]]; then
  uv pip install --python .venv/bin/python --requirement requirements.txt
  uv pip check --python .venv/bin/python
fi
exec .venv/bin/python scripts/yoxlama_08.py
