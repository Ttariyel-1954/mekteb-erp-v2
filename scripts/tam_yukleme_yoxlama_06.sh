#!/usr/bin/env bash
# Dərs 06 — Mac-da istehsal sınağı (Gunicorn).
#   bash scripts/tam_yukleme_yoxlama_06.sh --qur
#   bash scripts/tam_yukleme_yoxlama_06.sh --yoxla

set -euo pipefail
ROOT="${HOME}/mekteb-erp"
MODE="${1:---yoxla}"
if [[ "$MODE" != "--qur" && "$MODE" != "--yoxla" ]]; then
    echo "İstifadə: $0 [--qur|--yoxla]"; exit 2
fi
export PATH="/opt/homebrew/opt/postgresql@18/bin:/opt/homebrew/bin:/opt/homebrew/sbin:$PATH"
cd "$ROOT" || { echo "❌ Layihə qovluğu tapılmadı: $ROOT"; exit 1; }
if [[ ! -x .venv/bin/python ]]; then echo "❌ .venv yoxdur"; exit 1; fi
if [[ "$MODE" == "--qur" ]]; then
    uv pip install --python .venv/bin/python --requirement requirements.txt
    uv pip check --python .venv/bin/python
fi
if [[ ! -f scripts/yoxlama_06.py ]]; then echo "❌ scripts/yoxlama_06.py yoxdur"; exit 1; fi
echo "=== DƏRS 06 YOXLAMASI ==="
exec .venv/bin/python scripts/yoxlama_06.py
