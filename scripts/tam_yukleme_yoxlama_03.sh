#!/usr/bin/env bash
# Dərs 03 — Flask tətbiqinin əsası: yükləmə və yoxlama.
#
#   bash scripts/tam_yukleme_yoxlama_03.sh --qur
#   bash scripts/tam_yukleme_yoxlama_03.sh --yoxla
#
# --qur: .venv-dəki paketləri requirements.txt üzrə yeniləyir, sonra yoxlayır.
# --yoxla: heç nə dəyişmədən yalnız yoxlama işlədir.
# Bazaya heç bir INSERT/UPDATE/DELETE etmir.

set -euo pipefail
ROOT="${HOME}/mekteb-erp"
MODE="${1:---yoxla}"

usage() {
    echo "İstifadə: $0 [--qur|--yoxla]"
    echo "  --qur    paketləri requirements.txt ilə yenilə, sonra yoxla"
    echo "  --yoxla  yalnız Dərs 03 validatorunu işlət"
}
if [[ "$MODE" != "--qur" && "$MODE" != "--yoxla" ]]; then usage; exit 2; fi

export PATH="/opt/homebrew/opt/postgresql@18/bin:/opt/homebrew/bin:/opt/homebrew/sbin:$PATH"
cd "$ROOT" || { echo "❌ Layihə qovluğu tapılmadı: $ROOT"; exit 1; }

if [[ "$MODE" == "--qur" ]]; then
    if [[ ! -x .venv/bin/python ]]; then
        echo "❌ .venv yoxdur. Əvvəlcə Dərs 01-i tamamlayın."; exit 1
    fi
    uv pip install --python .venv/bin/python --requirement requirements.txt
    uv pip check --python .venv/bin/python
fi

if [[ ! -f scripts/yoxlama_03.py ]]; then
    echo "❌ scripts/yoxlama_03.py yoxdur."; exit 1
fi
if [[ ! -f .env ]]; then
    echo "❌ .env yoxdur; Dərs 01-i yoxlayın."; exit 1
fi

echo "=== DƏRS 03 YOXLAMASI ==="
exec .venv/bin/python scripts/yoxlama_03.py

