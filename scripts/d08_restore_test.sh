#!/usr/bin/env bash
# Dərs 08 — bərpa sınağı: dump-ı müvəqqəti test bazasına bərpa edir, sonra silir.
# İstifadə: bash scripts/d08_restore_test.sh /yol/mekteb_erp.dump
set -euo pipefail
cd "$HOME/mekteb-erp"
DUMP="${1:-}"
if [[ -z "$DUMP" || ! -s "$DUMP" ]]; then
  echo "İstifadə: bash scripts/d08_restore_test.sh DUMP_FAYLI"
  echo "Dump yoxdursa və ya boşdursa davam etmirik."
  exit 2
fi

rows=$(pg_restore --list "$DUMP" | grep -c 'TABLE DATA' || true)
if [[ "$rows" -ne 55 ]]; then
  echo "GÖZLƏNİLƏN 55 TABLE DATA, FAKTİKİ $rows — davam etmirik."
  exit 1
fi

TESTDB="mekteb_d08_restore_test_$(date +%s)_$$"
echo "Test bazası: $TESTDB"
cleanup() {
  dropdb -h localhost -U deepseek_admin --if-exists "$TESTDB" >/dev/null 2>&1 || true
}
trap cleanup EXIT

createdb -h localhost -U deepseek_admin "$TESTDB"
pg_restore -h localhost -U deepseek_admin -d "$TESTDB" --exit-on-error --no-owner "$DUMP"
row=$(psql -Xw -h localhost -U deepseek_admin -d "$TESTDB" -At -F '|' -c "SELECT (SELECT count(*) FROM mekteb.students), (SELECT count(*) FROM mekteb.timetable_entries), (SELECT count(*) FROM mekteb.teachers), (SELECT count(*) FROM mekteb.classes);")
echo "students|timetable|teachers|classes = $row"
if [[ "$row" != "1000|1131|64|40" ]]; then
  echo "BƏRPA SAYLARI GÖZLƏNİLƏN DEYİL — TEST UĞURSUZDUR."
  exit 1
fi
echo "BƏRPA TESTİ UĞURLUDUR — test bazası sonda silinəcək."
