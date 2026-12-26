#!/usr/bin/env bash
# Dərs 08 — Mac-dan VM-in sağlamlıq yoxlaması.
# İstifadə: cd ~/mekteb-erp && bash scripts/d08_saglamliq.sh
set -uo pipefail
cd "$HOME/mekteb-erp" || exit 2
KEY="$HOME/mekteb-erp/backups/ssh/mekteb_vm_d02"
SSH=(ssh -i "$KEY" -o IdentitiesOnly=yes -o BatchMode=yes -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o ConnectTimeout=8 tariyel@192.168.252.7)
fail=0

svc=$("${SSH[@]}" 'systemctl is-active mekteb-erp.service' 2>/dev/null || true)
if [ "$svc" = active ]; then echo "[OK] mekteb-erp.service active"; else echo "[FAIL] mekteb-erp.service: ${svc:-əlaqə yoxdur}"; fail=1; fi

ngx=$("${SSH[@]}" 'systemctl is-active nginx' 2>/dev/null || true)
if [ "$ngx" = active ]; then echo "[OK] nginx active"; else echo "[FAIL] nginx: ${ngx:-əlaqə yoxdur}"; fail=1; fi

health=$("${SSH[@]}" 'curl -ksS --max-time 5 https://127.0.0.1/health' 2>/dev/null || true)
if [[ "$health" == *'"status":"ok"'* && "$health" == *'"db":true'* ]]; then
  echo "[OK] HTTPS /health: $health"
else
  echo "[FAIL] HTTPS /health: ${health:-cavab yoxdur}"; fail=1
fi

disk=$("${SSH[@]}" "df --output=pcent / | tail -1 | tr -dc '0-9'" 2>/dev/null || true)
if [ -n "$disk" ] && [ "$disk" -lt 85 ]; then echo "[OK] disk istifadəsi: ${disk}%"; else echo "[FAIL] disk istifadəsi: ${disk:-ölçülmədi}%"; fail=1; fi

latest=$("${SSH[@]}" 'ls -t ~/backups/d07-*/mekteb_erp.dump 2>/dev/null | head -1' 2>/dev/null || true)
if [ -n "$latest" ]; then echo "[OK] son dump: $latest"; else echo "[FAIL] dump tapılmadı"; fail=1; fi

if [ "$fail" -eq 0 ]; then echo "NƏTİCƏ: hər şey qaydasındadır"; exit 0; else echo "NƏTİCƏ: $fail yoxlama uğursuzdur"; exit 1; fi
