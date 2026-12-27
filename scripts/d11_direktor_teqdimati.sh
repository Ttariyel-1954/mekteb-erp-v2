#!/usr/bin/env bash
# Dərs 11 — Məktəb direktoruna təqdimat: yoxla, serveri başlat, ssenarini göstər.
#   bash scripts/d11_direktor_teqdimati.sh            # yoxla + başlat
#   bash scripts/d11_direktor_teqdimati.sh --yoxla    # yalnız yoxlama
#   bash scripts/d11_direktor_teqdimati.sh --tez      # yoxlamasız başlat
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
PORT="${D11_PORT:-5099}"
BASE="http://127.0.0.1:${PORT}"
MODE="${1:---hamisi}"
SERVER_PID=""

case "$MODE" in
  --komek|-h|--help)
    cat <<'HELP'
İstifadə:
  bash scripts/d11_direktor_teqdimati.sh            # yoxla + serveri başlat
  bash scripts/d11_direktor_teqdimati.sh --yoxla    # yalnız hazırlıq yoxlaması
  bash scripts/d11_direktor_teqdimati.sh --tez      # yoxlamasız serveri başlat
  D11_PORT=5100 bash scripts/d11_direktor_teqdimati.sh
  D11_NO_OPEN=1 bash scripts/d11_direktor_teqdimati.sh   # brauzeri avtomatik açma
HELP
    exit 0 ;;
  --hamisi|--yoxla|--tez) ;;
  *) echo "Bilinməyən rejim: $MODE (--komek yazın)"; exit 2 ;;
esac

if [[ ! -x .venv/bin/python ]]; then
  echo "❌ .venv tapılmadı: $ROOT/.venv. Əvvəlcə quraşdırma addımlarını işlədin."
  exit 1
fi

echo "════════════════════════════════════════════════════════════════"
echo "  MƏKTƏB ERP — DİREKTORA TƏQDİMAT  ·  Dərs 11"
echo "  Layihə: $ROOT"
echo "════════════════════════════════════════════════════════════════"

if [[ "$MODE" == "--hamisi" || "$MODE" == "--yoxla" ]]; then
  echo
  echo "── 1/3 · Dərs 04 yoxlaması (əsas tətbiq) ──────────────────────"
  .venv/bin/python scripts/yoxlama_04.py | tail -4
  echo
  echo "── 2/3 · Dərs 09 yoxlaması (React nümunəsi + build) ───────────"
  .venv/bin/python scripts/yoxlama_09.py | tail -4
  echo
  echo "── 3/3 · Dərs 10 yoxlaması (Canlı API) ───────────────────────"
  .venv/bin/python scripts/yoxlama_10.py | tail -4
  echo
  echo "✅ Təqdimata hazırlıq yoxlaması bitdi."
fi

if [[ "$MODE" == "--yoxla" ]]; then
  echo
  echo "Növbəti addım:  bash scripts/d11_direktor_teqdimati.sh"
  echo "və ya serveri özünüz başladın:  .venv/bin/flask --app app run --host 127.0.0.1 --port 5099"
  exit 0
fi

# --- server: varsa istifadə et, yoxdursa başlat ---
cleanup() {
  if [[ -n "$SERVER_PID" ]] && kill -0 "$SERVER_PID" 2>/dev/null; then
    kill "$SERVER_PID" 2>/dev/null || true
    wait "$SERVER_PID" 2>/dev/null || true
  fi
}
trap cleanup EXIT INT TERM

if curl -fsS --max-time 2 "$BASE/login" 2>/dev/null | grep -q 'Məktəb ERP'; then
  echo
  echo "ℹ️  Bu portda Məktəb ERP serveri artıq işləyir: $BASE"
  echo "   Bu serveri istifadə edirik; skript onu dayandırmayacaq."
else
  if [[ "$MODE" == "--hamisi" || "$MODE" == "--tez" ]]; then
    .venv/bin/flask --app app run --host 127.0.0.1 --port "$PORT" > /tmp/d11_flask.log 2>&1 &
    SERVER_PID=$!
    READY=0
    for _ in $(seq 1 40); do
      if curl -fsS --max-time 2 "$BASE/login" 2>/dev/null | grep -q 'Məktəb ERP'; then READY=1; break; fi
      if ! kill -0 "$SERVER_PID" 2>/dev/null; then break; fi
      sleep 0.5
    done
    if [[ "$READY" != "1" ]]; then
      echo "❌ Flask serveri qalxmadı. Son log:"
      tail -20 /tmp/d11_flask.log 2>/dev/null || true
      exit 1
    fi
    echo
    echo "✅ Flask serveri hazırdır: $BASE"
  fi
fi

HEALTH="$(curl -fsS --max-time 5 "$BASE/health" 2>/dev/null || echo '—')"
echo "   Health: $HEALTH"

if [[ "${D11_NO_OPEN:-0}" != "1" ]] && command -v open >/dev/null 2>&1; then
  open "$BASE/login" 2>/dev/null || true
  echo "   Brauzer açıldı: $BASE/login"
fi

cat <<'PLAN'

┌──────────────────────────────────────────────────────────────────┐
│  TƏQDİMAT SƏNARİSİ — 7 DƏQİQƏ                                  │
├──────────────────────────────────────────────────────────────────┤
│  0:00  Giriş         http://127.0.0.1:5099/login                │
│        Demo giriş: admin / DemoPass123!                         │
│  0:40  Panel         KPI-lar, yaxınlaşan imtahanlar             │
│  1:40  Şagirdlər     "Məmməd" → 50 nəticə; Bax/Redaktə/Deaktiv  │
│  3:00  Müəllimlər    axtarış → Həftəlik cədvəli                 │
│  3:45  Siniflər      7D → Həftəlik cədvəli                      │
│  4:15  Dərs cədvəli  7D, Cümə → Plan 26 / Cədvəldə 26 / Boş 14 │
│  5:10  Rollar        admin-dən çıx → muellim01 ilə giriş        │
│  6:00  React UI      /static/demo-app/index.html               │
│  7:00  Canlı API     /static/demo-app/index.html#api  (read-only)│
└──────────────────────────────────────────────────────────────────┘
PLAN

cat <<EOF

Faydalı ünvanlar:
  • Giriş:          $BASE/login
  • Panel:          $BASE/
  • Təqdimat:       $BASE/static/teqdimat.html
  • React UI:       $BASE/static/demo-app/index.html
  • Canlı API:      $BASE/static/demo-app/index.html#api  (əvvəlcə login)

Qısa izah (direktora deyiləcək):
  "Bu, Məktəb ERP-dir. 1.000 aktiv şagird, 64 müəllim, 40 sinif və
   1.131 dərs yazısını bir ekranda göstərir. Axtarış, filtrlər və
   dərs cədvəli bir kliklə işləyir. Giriş rollar üzrə qorunur.
   Təhlükəsizlik, ehtiyat və bərpa sınağı artıq təhvil paketindədir."

Server işləyir. Təqdimatı bitirdikdə Ctrl+C basın — server avtomatik dayanacaq.
EOF

if [[ -n "$SERVER_PID" ]]; then
  wait "$SERVER_PID"
else
  echo
  echo "Artıq işləyən serveri bağlamaq üçün onu başladığınız terminalda Ctrl+C basın."
fi
