#!/usr/bin/env bash
# Dərs 02 — VM-dən gələn bazanın Mac-da bərpası üçün tam yükləmə/yoxlama.
#
# İstifadə:
#   cd ~/mekteb-erp
#   bash scripts/tam_yukleme_yoxlama_02.sh --qur
#   bash scripts/tam_yukleme_yoxlama_02.sh --yoxla
#
# --qur: rolları yaradır; mekteb_erp yoxdursa dump-dan bərpa edir.
#        Mövcud mekteb_erp bazasını SİLMİR və dəyişmir.
# ADMIN_DB_USER ilə PostgreSQL admin rolunu dəyişmək olar (default: deepseek_admin).

set -euo pipefail

ROOT="${HOME}/mekteb-erp"
MODE="${1:---yoxla}"
ADMIN_DB_USER="${MEK_ADMIN_DB_USER:-deepseek_admin}"
DUMP="$ROOT/backups/vm/mekteb_erp.dump"
SHA="$ROOT/backups/vm/mekteb_erp.dump.sha256"

usage() {
    echo "İstifadə: $0 [--qur|--yoxla]"
    echo "  --qur    rolları hazırla; mekteb_erp yoxdursa dump-dan bərpa et; yoxla"
    echo "  --yoxla  heç nə dəyişmədən yalnız yoxla"
}

if [[ "$MODE" != "--qur" && "$MODE" != "--yoxla" ]]; then usage; exit 2; fi
if [[ "$(uname -s)" != "Darwin" ]]; then
    echo "❌ Bu skript macOS üçündür; indiki sistem: $(uname -s)"; exit 1
fi

export PATH="/opt/homebrew/opt/postgresql@18/bin:/opt/homebrew/bin:/opt/homebrew/sbin:$PATH"
cd "$ROOT" || { echo "❌ Layihə qovluğu yoxdur: $ROOT"; exit 1; }
echo "Layihə qovluğu: $ROOT"

if [[ ! -x .venv/bin/python ]]; then
    echo "❌ .venv yoxdur. Əvvəlcə Dərs 01-i tamamlayın."; exit 1
fi
if [[ ! -f "$DUMP" ]]; then
    echo "❌ Dump yoxdur: $DUMP"
    echo "  VM-dən dump-u Mac-a köçürüb bu faylı yerləşdirin."
    exit 1
fi
if [[ ! -f "$SHA" ]]; then
    echo "❌ SHA-256 manifesti yoxdur: $SHA"; exit 1
fi

echo
echo "=== 1/4 Dump bütövlüyü ==="
(cd "$(dirname "$DUMP")" && shasum -a 256 -c "$(basename "$SHA")")

if [[ "$MODE" == "--qur" ]]; then
    if ! pg_isready -q; then
        echo "❌ PostgreSQL işləmir. Əvvəlcə: brew services start postgresql@18"
        exit 1
    fi
    psql -Xw -h localhost -U "$ADMIN_DB_USER" -d postgres -At -c "SELECT 1" >/dev/null \
        || { echo "❌ '$ADMIN_DB_USER' ilə PostgreSQL-ə qoşulmaq olmur."; exit 1; }

    echo
    echo "=== 2/4 Rolların hazırlanması ==="
    [[ -f baza/00_roles.sql ]] || { echo "❌ baza/00_roles.sql yoxdur"; exit 1; }
    psql -Xw -h localhost -U "$ADMIN_DB_USER" -d postgres -v ON_ERROR_STOP=1 \
        -f baza/00_roles.sql >/dev/null
    psql -Xw -h localhost -U "$ADMIN_DB_USER" -d postgres -v ON_ERROR_STOP=1 \
        -c "GRANT mekteb_owner TO \"$ADMIN_DB_USER\" WITH SET TRUE;" >/dev/null
    echo "Rollar hazırdır: mekteb_owner (NOLOGIN), mekteb_app, mekteb_ro"

    echo
    echo "=== 3/4 Bazanın bərpası ==="
    DB_EXISTS="$(psql -Xw -h localhost -U "$ADMIN_DB_USER" -d postgres -At \
        -c "SELECT 1 FROM pg_database WHERE datname='mekteb_erp'")"
    if [[ "$DB_EXISTS" == "1" ]]; then
        echo "ℹ️  mekteb_erp artıq mövcuddur — --qur onu əvəz etmir."
    else
        pg_restore -w -h localhost -U "$ADMIN_DB_USER" -d postgres \
            --create --exit-on-error "$DUMP"
        echo "✅ mekteb_erp dump-dan bərpa olundu"
    fi
fi

echo
echo "=== 4/4 Dərs 02 yoxlaması ==="
exec .venv/bin/python scripts/yoxlama_02.py
