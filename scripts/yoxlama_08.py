#!/usr/bin/env python3
"""Dərs 08 — Təhvil və bərpa validatoru.

İstifadə:
    cd ~/mekteb-erp
    .venv/bin/python scripts/yoxlama_08.py

Skript lokal sənədləri yoxlayır, d08_saglamliq.sh vasitəsilə VM-in
sağlamlığını real yoxlayır və d08_restore_test.sh ilə ehtiyatı
müvəqqəti test bazasına bərpa edir. Sonda test bazası silinir.
"""
from pathlib import Path
import json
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


def run(args):
    return subprocess.run(args, cwd=ROOT, text=True, capture_output=True)


print("=" * 72)
print("MƏKTƏB ERP — DƏRS 08 YOXLAMASI (Təhvil və bərpa)")
print("=" * 72)

section("1. FAYLLAR VƏ SƏHİFƏ STRUKTURU")
files = [
    "dersler/ders_08.html", "scripts/yoxlama_08.py",
    "scripts/tam_yukleme_yoxlama_08.sh", "scripts/d08_saglamliq.sh",
    "scripts/d08_restore_test.sh", "docs/ders08_qebul_akti.md",
    "docs/ders08_istifadeci_qellavuzu.md", "docs/ders08_berpa_sinagi.md",
]
for f in files:
    check((ROOT / f).is_file(), f"fayl var: {f}")

page = (ROOT / "dersler/ders_08.html").read_text(encoding="utf-8")
count = len(page.splitlines())
check(count >= 1700, f"Dərs 08 səhifəsi 1700+ sətir (faktiki {count})")
for sid in ["giris", "qaydalar"] + [f"m{i}" for i in range(10)] + ["sozluk"]:
    check(f'id="{sid}"' in page, f"bölmə var: {sid}")
check(page.count('class="tests"') == 10, "10 test bloku var")
qc = [len(re.findall(r"<li>", m.group(1).split("<details>")[0]))
      for m in re.finditer(r'<div class="tests">(.*?)</div>', page, re.S)]
check(len(qc) == 10 and all(n == 5 for n in qc), f"10×5 = 50 sual (faktiki {sum(qc)})")
for term in ["monitorinq", "bərpa sınağı", "qəbul aktı", "1000", "1131"]:
    check(term.lower() in page.lower(), f"səhifədə mövzu: {term}")

bad = []
for value in re.findall(r'(?:href|src)="([^"]+)"', page):
    if value.startswith(("http", "#", "mailto:")):
        continue
    if not (ROOT / "dersler" / value).exists():
        bad.append(value)
check(not bad, f"nisbi linklər mövcuddur ({len(bad)} sınıq)")
for v in bad:
    print("    yoxdur:", v)

idx = (ROOT / "dersler/index.html").read_text(encoding="utf-8")
check('href="ders_08.html"' in idx and "Dərs 08 · hazır" in idx,
      "index-də Dərs 08 kartı hazırdır")
d7 = (ROOT / "dersler/ders_07.html").read_text(encoding="utf-8")
check('href="ders_08.html"' in d7, "Dərs 07-dən Dərs 08-ə link var")
readme = (ROOT / "README.md").read_text(encoding="utf-8")
check("Dərs 08" in readme, "README Dərs 08-i qeyd edir")

section("2. SƏNƏDLƏR")
akti = (ROOT / "docs/ders08_qebul_akti.md").read_text(encoding="utf-8")
for token in ["Yoxlama siyahısı", "Commit", "Qəbul edildi", "İmzalar",
              "Təhvil verən", "Qəbul edən", "1000"]:
    check(token in akti, f"qəbul aktında var: {token}")
qolu = (ROOT / "docs/ders08_istifadeci_qellavuzu.md").read_text(encoding="utf-8")
for token in ["admin", "muellim01", "Dərs cədvəli", "Çıxış", ".env"]:
    check(token in qolu, f"istifadəçi bələdçisində var: {token}")
bs = (ROOT / "docs/ders08_berpa_sinagi.md").read_text(encoding="utf-8")
for token in ["1000", "1131", "64", "40", "55", "SHA-256", "test bazası"]:
    check(token.lower() in bs.lower(), f"bərpa qeydində var: {token}")

section("3. SKRİPT MƏZMUNU")
mon = (ROOT / "scripts/d08_saglamliq.sh").read_text(encoding="utf-8")
for token in ["systemctl is-active mekteb-erp.service", "nginx",
              "https://127.0.0.1/health", "df --output=pcent", "d07-", "NƏTİCƏ"]:
    check(token in mon, f"monitorinq skriptində var: {token}")
rs = (ROOT / "scripts/d08_restore_test.sh").read_text(encoding="utf-8")
for token in ["pg_restore --list", "TABLE DATA", "createdb", "pg_restore",
              "trap cleanup EXIT", "dropdb", "1000|1131|64|40", "TABLE DATA"]:
    check(token in rs, f"bərpa skriptində var: {token}")
for f in ["scripts/d08_saglamliq.sh", "scripts/d08_restore_test.sh",
          "scripts/tam_yukleme_yoxlama_08.sh"]:
    check(os.access(ROOT / f, os.X_OK), f"icra olunandır: {f}")
    r = run(["bash", "-n", f])
    check(r.returncode == 0, f"bash -n uğurludur: {f}")
r = run([sys.executable, "-m", "py_compile", "scripts/yoxlama_08.py"])
check(r.returncode == 0, "yoxlama_08.py py_compile uğurludur")

section("4. REAL MONİTORİNQ")
r = run(["bash", "scripts/d08_saglamliq.sh"])
check(r.returncode == 0, "d08_saglamliq.sh 0 kodu ilə bitdi")
check(r.stdout.count("[OK]") >= 5, f"monitorinqdə ən azı 5 [OK] (faktiki {r.stdout.count('[OK]')})")
check("NƏTİCƏ: hər şey qaydasındadır" in r.stdout, "monitorinq uğurlu nəticə verdi")
print(r.stdout.rstrip())
if r.stderr.strip():
    print("stderr:", r.stderr[:500])

section("5. REAL BƏRPA SINAĞI")
dump = ROOT / "backups/vm/mekteb_erp.dump"
check(dump.is_file() and dump.stat().st_size > 100000, "backup/vm/mekteb_erp.dump mövcuddur")
r = run(["bash", "scripts/d08_restore_test.sh", str(dump)])
check(r.returncode == 0, "d08_restore_test.sh 0 kodu ilə bitdi")
check("students|timetable|teachers|classes = 1000|1131|64|40" in r.stdout,
      "bərpa nəticəsi 1000|1131|64|40")
check("BƏRPA TESTİ UĞURLUDUR" in r.stdout, "bərpa sınağı uğurludur")
print(r.stdout.rstrip())
if r.stderr.strip():
    print("stderr:", r.stderr[:500])
left = run(["psql", "-Xw", "-h", "localhost", "-U", "deepseek_admin", "-d", "postgres",
            "-Atc", "SELECT datname FROM pg_database WHERE datname LIKE 'mekteb_d08_restore_test_%';"])
check(left.returncode == 0 and not left.stdout.strip(),
      "test bazası qalmadı (mekteb_d08_restore_test_% boşdur)")

section("6. YEKUN")
check("VM I terminalı" in page and "Mac terminalı" in page,
      "səhifədə terminal etiketləri var")
check("bash scripts/d08_saglamliq.sh" in page and
      "bash scripts/d08_restore_test.sh" in page,
      "səhifə iki əsas yoxlama skriptini göstərir")
check("v1.0.0" in page, "təhvil etiketi (v1.0.0) sənəddə var")

print("\n" + "=" * 72)
print(f"YEKUN NƏTİCƏ: {passed} PASS, {failed} FAIL")
print("=" * 72)
if failed:
    print("Yuxarıdakı [FAIL] sətirlərini düzəldin və skripti yenidən işlədin.")
    sys.exit(1)
print("HƏR ŞEY HAZIRDIR: Dərs 08 — təhvil və bərpa yoxlanılıb.")
sys.exit(0)
