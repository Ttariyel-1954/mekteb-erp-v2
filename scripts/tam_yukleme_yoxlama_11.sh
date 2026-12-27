#!/usr/bin/env bash
# Dərs 11 — Direktora təqdimatın hazırlığını yoxla (server başlatma).
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
exec "$ROOT/scripts/d11_direktor_teqdimati.sh" --yoxla
