#!/usr/bin/env bash
# Dərs 07 — Mac-dan HTTPS login yoxlaması.
# İstifadə: cd ~/mekteb-erp && bash scripts/d07_https_login.sh
set -euo pipefail
cd "$HOME/mekteb-erp"
CA=/tmp/mekteb-ca.crt
SSHKEY=~/mekteb-erp/backups/ssh/mekteb_vm_d02
scp -q -i "$SSHKEY" -o IdentitiesOnly=yes -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null tariyel@192.168.252.7:/etc/mekteb-ssl/mekteb-ca.crt "$CA"
BASE=https://mekteb-erp.local
JAR=/tmp/mekteb_d07_cookies.txt
rm -f "$JAR"
curl_d07() { curl -sS --cacert "$CA" --resolve mekteb-erp.local:443:192.168.252.7 "$@"; }
curl_d07 -c "$JAR" "$BASE/login" -o /tmp/mekteb_d07_login.html
TOKEN=$(sed -n 's/.*name="csrf_token" value="\([^"]*\)".*/\1/p' /tmp/mekteb_d07_login.html | head -1)
echo "token uzunluğu: ${#TOKEN}"
curl_d07 -b "$JAR" -c "$JAR" -D /tmp/mekteb_d07_login_headers.txt -o /tmp/mekteb_d07_login_body.html -X POST "$BASE/login" --data-urlencode "username=admin" --data-urlencode "password=DemoPass123!" --data-urlencode "csrf_token=$TOKEN"
curl_d07 -b "$JAR" -c "$JAR" "$BASE/" -o /tmp/mekteb_d07_dash.html -w 'dashboard: %{http_code}\n'
grep -o 'Sistem Administratoru' /tmp/mekteb_d07_dash.html | head -1
grep -i '^set-cookie:' /tmp/mekteb_d07_login_headers.txt | head -1 | cut -c1-220
