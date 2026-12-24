#!/usr/bin/env bash
# Dərs 01 — Məktəb ERP: Mac mühiti və layihə skeleti üçün tam yükləmə/yoxlama.
#
# İstifadə:
#   cd ~/mekteb-erp
#   bash scripts/tam_yukleme_yoxlama_01.sh --qur
#   bash scripts/tam_yukleme_yoxlama_01.sh --yoxla
#
# Bu skript bazaya toxunmur, heç nəyi silmir.
# --qur rejimi Homebrew paketlərini və .venv-i hazırlayır.

set -euo pipefail

ROOT="${HOME}/mekteb-erp"
MODE="${1:---yoxla}"

usage() {
    echo "İstifadə: $0 [--qur|--yoxla]"
    echo "  --qur    Homebrew alətlərini, PostgreSQL 18-i və .venv-i hazırla; sonra yoxla"
    echo "  --yoxla  yalnız Dərs 01 yoxlamasını işlət (heç nəyi dəyişmir)"
}

if [[ "$MODE" != "--qur" && "$MODE" != "--yoxla" ]]; then
    usage
    exit 2
fi
if [[ "$(uname -s)" != "Darwin" ]]; then
    echo "❌ Bu skript macOS üçündür; indiki sistem: $(uname -s)"
    exit 1
fi

export PATH="/opt/homebrew/opt/postgresql@18/bin:/opt/homebrew/bin:/opt/homebrew/sbin:$PATH"
cd "$ROOT" || { echo "❌ Layihə qovluğu tapılmadı: $ROOT"; exit 1; }
echo "Layihə qovluğu: $ROOT"

if [[ "$MODE" == "--qur" ]]; then
    echo
    echo "=== 1/4 Homebrew alətləri ==="
    if ! command -v brew >/dev/null 2>&1; then
        echo "❌ Homebrew yoxdur. Əvvəlcə https://brew.sh ünvanındakı təlimatı icra edin."
        exit 1
    fi
    brew --version | head -1
    for formula in git python@3.14 uv postgresql@18 nginx openssl; do
        if brew list "$formula" >/dev/null 2>&1; then
            echo "VAR: $formula"
        else
            echo "QURAŞDIRILIR: $formula"
            brew install "$formula"
        fi
    done

    echo
    echo "=== 2/4 PostgreSQL 18 ==="
    if ! pg_isready -q; then
        brew services start postgresql@18
        sleep 2
    fi
    pg_isready
    psql --version

    echo
    echo "=== 3/4 .venv və Python paketləri ==="
    if [[ ! -x .venv/bin/python ]]; then
        uv venv --python 3.14 .venv
    fi
    [[ -f requirements.txt ]] || { echo "❌ requirements.txt yoxdur"; exit 1; }
    uv pip install --python .venv/bin/python --requirement requirements.txt
    uv pip freeze --python .venv/bin/python > requirements.lock
fi

if [[ ! -x .venv/bin/python ]]; then
    echo "❌ .venv yoxdur. Əvvəlcə: bash scripts/tam_yukleme_yoxlama_01.sh --qur"
    exit 1
fi
if [[ ! -f .env ]]; then
    echo "❌ .env yoxdur. Dərs 01-in .env addımını icra edin."
    exit 1
fi
if [[ ! -f scripts/yoxlama_01.py ]]; then
    echo "❌ scripts/yoxlama_01.py yoxdur."
    exit 1
fi

chmod 600 .env 2>/dev/null || true

echo
echo "=== DƏRS 01 YOXLAMASI ==="
exec .venv/bin/python scripts/yoxlama_01.py

