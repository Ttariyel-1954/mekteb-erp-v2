#!/usr/bin/env python3
"""Dərs 07 — VM-ə deploy (systemd, Nginx, HTTPS) validatoru.

Yalnız yerli faylları və deploy konfiqlərini oxuyur; VM-də heç nə
dəyişmir, sudo istəmir. VM-də əl əməliyyatları üçün Dərs 07 səhifəsindəki
mərhələləri izləyin.
"""
from pathlib import Path
import os
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
passed = 0
failed = 0


def section(title):
    print("\n" + title)
    print("-" * len(title))


def check(cond, msg):
    global passed, failed
    if cond:
        passed += 1
        print(f"  [PASS] {msg}")
    else:
        failed += 1
        print(f"  [FAIL] {msg}")
    return bool(cond)


print("=" * 72)
print("MƏKTƏB ERP — DƏRS 07 YOXLAMASI (VM deploy / Nginx / systemd / HTTPS)")
print("=" * 72)

section("1. FAYLLAR VƏ SƏHİFƏ")
files = ["dersler/ders_07.html", "scripts/yoxlama_07.py",
         "scripts/tam_yukleme_yoxlama_07.sh",
         "deploy/mekteb-erp.service", "deploy/mekteb-erp.nginx.conf",
         "deploy/mekteb-erp.http.conf", "deploy/sertifikat_yarat_07.sh",
         "deploy/README.md", "docs/ders07_vm_deploy.md",
         "scripts/d07_dump.sh", "scripts/d07_config_backup.sh"]
for f in files:
    check((ROOT / f).is_file(), f"fayl var: {f}")

page = (ROOT / "dersler/ders_07.html").read_text(encoding="utf-8")
lines = len(page.splitlines())
check(lines >= 1700, f"Dərs 07 səhifəsi 1700+ sətir (faktiki {lines})")
for sid in ["giris", "qaydalar"] + [f"m{i}" for i in range(10)] + ["sozluk", "elave-a"]:
    check(f'id="{sid}"' in page, f"bölmə var: {sid}")
check(page.count('class="tests"') == 10, "10 test bloku var")
qc = [len(re.findall(r"<li>", m.group(1).split("<details>")[0]))
      for m in re.finditer(r'<div class="tests">(.*?)</div>', page, re.S)]
check(len(qc) == 10 and all(n == 5 for n in qc), f"10×5 = 50 sual (faktiki {sum(qc)})")
for term in ["systemd", "Nginx", "wsgi:application", "UFW", "HTTPS", "SSL"]:
    check(term.lower() in page.lower(), f"səhifədə mövzu var: {term}")
# wsgi:application check is separate exact token
check("wsgi:application" in page, "səhifədə wsgi:application ünvanı var")

bad = []
for value in re.findall(r'(?:href|src)="([^"]+)"', page):
    if value.startswith(("http", "#", "mailto:")):
        continue
    if not (ROOT / "dersler" / value).exists():
        bad.append(value)
check(not bad, f"nisbi linklər mövcuddur ({len(bad)} sınıq)")
for b in bad:
    print("   ", b)

index = (ROOT / "dersler/index.html").read_text(encoding="utf-8")
check('href="ders_07.html"' in index and "Dərs 07 · hazır" in index,
      "index-də Dərs 07 kartı hazırdır")
d6 = (ROOT / "dersler/ders_06.html").read_text(encoding="utf-8")
check('href="ders_07.html"' in d6, "Dərs 06-dan Dərs 07-yə link var")
readme = (ROOT / "README.md").read_text(encoding="utf-8")
check("Dərs 07" in readme, "README Dərs 07-ni qeyd edir")

check("VM I terminalı" in page and "VM II terminalı" in page, "terminal adları VM I / VM II ayrımı ilə göstərilib")

section("2. systemd UNIT FAYLI")
unit = (ROOT / "deploy/mekteb-erp.service").read_text(encoding="utf-8")
for token in ["[Unit]", "[Service]", "[Install]", "User=tariyel",
              "WorkingDirectory=/home/tariyel/mekteb-erp",
              "After=network-online.target",
              "Description=Mekteb ERP", "Restart=on-failure",
              "NoNewPrivileges=true", "StandardOutput=journal",
              "ExecStart=/home/tariyel/mekteb-erp/.venv/bin/gunicorn",
              "wsgi:application", "WantedBy=multi-user.target"]:
    check(token in unit, f"unit-də var: {token}")
check(".venv/bin/gunicorn" in unit and "--config" in unit and "gunicorn.conf.py" in unit,
      "unit ExecStart gunicorn + config göstərir")
check(not re.search(r"wsgi:app(?![a-z])", unit), "unit köhnə wsgi:app ünvanını işlətmir")

section("3. NGINX HTTP VƏ HTTPS KONFİQLƏRİ")
http = (ROOT / "deploy/mekteb-erp.http.conf").read_text(encoding="utf-8")
check("listen 80" in http and "proxy_pass http://127.0.0.1:8000" in http,
      "HTTP konfiq 80-dən 127.0.0.1:8000-ə proxy edir")
check("ssl_certificate" not in http, "HTTP konfiq hələ TLS tələb etmir")

ng = (ROOT / "deploy/mekteb-erp.nginx.conf").read_text(encoding="utf-8")
for token in ["listen 80", "listen 443 ssl", "ssl_certificate",
              "ssl_certificate_key", "/etc/mekteb-ssl/mekteb-erp.crt",
              "return 301 https://$host$request_uri",
              "proxy_pass http://127.0.0.1:8000",
              "proxy_set_header Host $host",
              "X-Forwarded-For", "X-Forwarded-Proto",
              "X-Content-Type-Options", "Strict-Transport-Security",
              "client_max_body_size"]:
    check(token in ng, f"nginx-də var: {token}")
check("ssl_protocols TLSv1.2 TLSv1.3" in ng, "TLS 1.2 + TLS 1.3 aktivdir")
check("location /" in ng, "location / proxy bloku var")

section("4. SERTİFİKAT VƏ TƏHLÜKƏSİZLİK")
cert = (ROOT / "deploy/sertifikat_yarat_07.sh").read_text(encoding="utf-8")
for token in ["mekteb-ca.crt", "mekteb-erp.crt", "mekteb-erp.key",
              "subjectAltName", "mekteb-erp.local", "IP.2=", "openssl verify",
              "update-ca-certificates", "chmod 600"]:
    check(token in cert, f"sertifikat skriptində var: {token}")
check(os.access(ROOT / "deploy/sertifikat_yarat_07.sh", os.X_OK), "sertifikat skripti icra olunandır")
gc = (ROOT / "gunicorn.conf.py").read_text(encoding="utf-8")
check('bind = "127.0.0.1:8000"' in gc or "bind = '127.0.0.1:8000'" in gc,
      "gunicorn.conf.py 127.0.0.1:8000 bind edir")
check("UFW" in page and "ufw allow 443/tcp" in page, "UFW və 443 qaydası sənəddədir")

section("5. SİNTAKSİS")
for f in ["wsgi.py", "gunicorn.conf.py", "scripts/yoxlama_07.py"]:
    r = subprocess.run([sys.executable, "-m", "py_compile", f], cwd=ROOT,
                       text=True, capture_output=True)
    check(r.returncode == 0, f"py_compile uğurlu: {f}")
r = subprocess.run(["bash", "-n", "deploy/sertifikat_yarat_07.sh"], cwd=ROOT,
                   text=True, capture_output=True)
check(r.returncode == 0, "sertifikat skripti bash -n xətasızdır")

try:
    import runpy
    c = runpy.run_path("gunicorn.conf.py")
    check(c.get("workers") == 2 and c.get("bind") == "127.0.0.1:8000",
          "gunicorn.conf.py: 2 worker, 127.0.0.1:8000")
except Exception as exc:
    check(False, f"gunicorn.conf.py oxunmur: {exc}")

section("6. DEPLOY TƏLİMATI")
check("ssh " in page and "192.168.252.7" in page, "SSH və VM IP təlimati var")
check("systemctl enable --now mekteb-erp.service" in page, "enable --now təlimati var")
check("sudo nginx -t" in page and "systemctl reload nginx" in page, "nginx -t + reload var")
check("journalctl -u mekteb-erp" in page, "journalctl təlimati var")
check("git pull --ff-only" in page, "yeniləmə axını (git pull --ff-only) var")
check("rollback" in page.lower(), "rollback bölməsi var")

dd = (ROOT / "scripts/d07_dump.sh").read_text(encoding="utf-8")
check("export PGPASSWORD=" in dd and "unset PGPASSWORD" in dd,
      "d07_dump.sh .env-dən parolu götürüb unset edir")
check("mkdir -p" in dd and "pg_restore --list" in dd,
      "d07_dump.sh qovluq yaradır və dump-ı yoxlayır")
cb = (ROOT / "scripts/d07_config_backup.sh").read_text(encoding="utf-8")
check("mkdir -p" in cb and "mekteb-ssl" in cb and "sudo cp" in cb,
      "d07_config_backup.sh qovluq yaradıb konfiqləri köçürür")
check("bash scripts/d07_dump.sh" in page, "səhifə d07_dump.sh çağırışını göstərir")
check("bash scripts/d07_config_backup.sh" in page, "səhifə d07_config_backup.sh çağırışını göstərir")

check("git@github.com:Ttariyel-1954/mekteb-erp-v2.git" in page,
      "səhifə SSH remote URL-i göstərir")
check("ca-certificates.conf" in page and "update-ca-certificates --fresh" in page,
      "CA anbarının bərpası sənəddə izah olunub")
check("ca-certificates.conf" in (ROOT / "deploy/sertifikat_yarat_07.sh").read_text(),
      "sertifikat skripti CA konfiqini qoruyur")

print("\n" + "=" * 72)
print(f"YEKUN NƏTİCƏ: {passed} PASS, {failed} FAIL")
print("=" * 72)
if failed:
    print("Yuxarıdakı [FAIL] sətirlərini düzəldin və skripti yenidən işlədin.")
    sys.exit(1)
print("DƏRS 07 DEPLOY KONFİQLƏRİ HAZIRDIR: systemd, Nginx, HTTPS, UFW təlimatları.")
sys.exit(0)
