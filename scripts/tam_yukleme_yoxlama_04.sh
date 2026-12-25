#!/usr/bin/env bash
# Dərs 04 — tam tətbiq + dərs cədvəli: yükləmə və yoxlama.
#
#   bash scripts/tam_yukleme_yoxlama_04.sh --qur
#   bash scripts/tam_yukleme_yoxlama_04.sh --yoxla
#
# --qur: .venv-dəki paketləri requirements.txt üzrə yeniləyir, sonra yoxlayır.
# --yoxla: heç nə dəyişmədən yalnız yoxlama işlədir.
# Validator müvəqqəti bir dərs əlavə edib silir; sonda cəmi yenə 1131 olur.

set -euo pipefail
ROOT="${HOME}/mekteb-erp"
MODE="${1:---yoxla}"

usage() {
    echo "İstifadə: $0 [--qur|--yoxla]"
    echo "  --qur    paketləri requirements.txt ilə yenilə, sonra yoxla"
    echo "  --yoxla  yalnız Dərs 04 validatorunu işlət"
}
if [[ "$MODE" != "--qur" && "$MODE" != "--yoxla" ]]; then usage; exit 2; fi

export PATH="/opt/homebrew/opt/postgresql@18/bin:/opt/homebrew/bin:/opt/homebrew/sbin:$PATH"
cd "$ROOT" || { echo "❌ Layihə qovluğu tapılmadı: $ROOT"; exit 1; }
if [[ ! -x .venv/bin/python ]]; then echo "❌ .venv yoxdur. Əvvəlcə Dərs 01-i tamamlayın."; exit 1; fi

if [[ "$MODE" == "--qur" ]]; then
    uv pip install --python .venv/bin/python --requirement requirements.txt
    uv pip check --python .venv/bin/python
fi

if [[ ! -f scripts/yoxlama_04.py ]]; then echo "❌ scripts/yoxlama_04.py yoxdur."; exit 1; fi
if [[ ! -f .env ]]; then echo "❌ .env yoxdur; Dərs 01-i yoxlayın."; exit 1; fi

echo "=== DƏRS 04 YOXLAMASI ==="
exec .venv/bin/python scripts/yoxlama_04.py
