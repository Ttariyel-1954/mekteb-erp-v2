#!/usr/bin/env python3
"""Dərs 11 — Direktora təqdimat validatoru."""
from pathlib import Path
import os
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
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
print("MƏKTƏB ERP — DƏRS 11 YOXLAMASI (Direktora təqdimat)")
print("=" * 72)

section("1. FAYLLAR VƏ SƏHİFƏ")
files = [
    "dersler/ders_11.html", "docs/ders11_direktor_teqdimati.md",
    "scripts/d11_direktor_teqdimati.sh", "scripts/tam_yukleme_yoxlama_11.sh",
    "scripts/yoxlama_11.py",
]
for f in files:
    check((ROOT / f).is_file(), f"fayl var: {f}")
for f in ["scripts/d11_direktor_teqdimati.sh", "scripts/tam_yukleme_yoxlama_11.sh"]:
    check(os.access(ROOT / f, os.X_OK), f"icra olunandır: {f}")

page = (ROOT / "dersler/ders_11.html").read_text(encoding="utf-8")
lines = len(page.splitlines())
check(lines >= 1400, f"səhifə 1400+ sətir (faktiki {lines})")
for sid in ["giris", "qaydalar"] + [f"m{i}" for i in range(10)] + ["elave-a", "sozluk"]:
    check(f'id="{sid}"' in page, f"bölmə var: {sid}")
check(page.count('class="tests"') == 10, "10 test bloku var")
qc = [len(re.findall(r"<li>", m.group(1).split("<details>")[0]))
      for m in re.finditer(r'<div class="tests">(.*?)</div>', page, re.S)]
check(len(qc) == 10 and all(n == 5 for n in qc), f"10×5 = 50 sual (faktiki {sum(qc)})")
for term in ["admin", "DemoPass123!", "Məmməd", "50 nəticə", "Dərs cədvəli",
             "Plan 26", "Cədvəldə 26", "Boş 14", "muellim01", "403",
             "React UI nümunəsi", "Canlı API", "d11_direktor_teqdimati.sh"]:
    check(term in page, f"səhifədə var: {term}")
check("Akitiv" not in page and "<=api" not in page, "səhifədə məlum yazı səhvi yoxdur")

ip = (ROOT / "dersler/index.html").read_text(encoding="utf-8")
check('href="ders_11.html"' in ip and "Dərs 11 · hazır" in ip, "index-də Dərs 11 kartı hazırdır")
d10 = (ROOT / "dersler/ders_10.html").read_text(encoding="utf-8")
check('href="ders_11.html"' in d10, "Dərs 10-dan Dərs 11-ə link var")
readme = (ROOT / "README.md").read_text(encoding="utf-8")
check("Dərs 11" in readme, "README Dərs 11-i qeyd edir")

section("2. BİR KOMANDA SCRIPTİ")
script = (ROOT / "scripts/d11_direktor_teqdimati.sh").read_text(encoding="utf-8")
for token in ["--yoxla", "--tez", "--komek", "yoxlama_04.py", "yoxlama_09.py",
              "yoxlama_10.py", ".venv/bin/flask --app app run",
              "D11_PORT", "D11_NO_OPEN", "trap cleanup EXIT INT TERM",
              "curl -fsS", "/health", "Ctrl+C", "TƏQDİMAT SƏNARİSİ"]:
    check(token in script, f"scriptdə var: {token}")
r = subprocess.run(["bash", "-n", "scripts/d11_direktor_teqdimati.sh"],
                   cwd=ROOT, text=True, capture_output=True)
check(r.returncode == 0, "scriptin bash sintaksisi uğurludur")
r = subprocess.run(["bash", "-n", "scripts/tam_yukleme_yoxlama_11.sh"],
                   cwd=ROOT, text=True, capture_output=True)
check(r.returncode == 0, "tam scriptin bash sintaksisi uğurludur")
wrapper = (ROOT / "scripts/tam_yukleme_yoxlama_11.sh").read_text(encoding="utf-8")
check("d11_direktor_teqdimati.sh" in wrapper and "--yoxla" in wrapper,
      "tam_yukleme_yoxlama_11.sh təqdimat scriptini çağırır")

section("3. YALNIZ YOXLAMA RЕJİMİ")
env = os.environ.copy()
if Path("/opt/homebrew/bin/node").exists():
    env["PATH"] = "/opt/homebrew/bin:" + env.get("PATH", "")
r = subprocess.run(["bash", "scripts/d11_direktor_teqdimati.sh", "--yoxla"],
                   cwd=ROOT, env=env, text=True, capture_output=True)
out = r.stdout + "\n" + r.stderr
check(r.returncode == 0, "d11_direktor_teqdimati.sh --yoxla 0 kodu ilə bitdi")
for needle in ["76 PASS, 0 FAIL", "100 PASS, 0 FAIL", "116 PASS, 0 FAIL",
               "Təqdimata hazırlıq yoxlaması bitdi"]:
    check(needle in out, f"--yoxla çıxışında: {needle}")
if r.returncode != 0:
    print(out[-2000:])

section("4. TƏQDİMAT SƏNƏDİ")
doc = (ROOT / "docs/ders11_direktor_teqdimati.md").read_text(encoding="utf-8")
for token in ["bir komanda", "admin", "muellim01", "React nümunəsi", "Canlı API", "Ctrl+C"]:
    check(token.lower() in doc.lower(), f"sənəddə var: {token}")
check("`localStorage`" in doc, "sənəd demo/real fərqini qeyd edir")

section("5. TƏTBİQİN SAĞLAMLIĞI")
from app import create_app
app = create_app({"TESTING": True})
rules = list(app.url_map.iter_rules())
check(len(rules) == 22, f"route sayı 22 qalır (faktiki {len(rules)})")
c = app.test_client()
check(c.get("/login").status_code == 200, "login səhifəsi 200")
check(c.get("/api/v1/stats").status_code == 401, "anonim API 401")
with c.session_transaction() as sess:
    sess["user_id"] = 1
r = c.get("/")
check(r.status_code == 200 and "1,000" in r.get_data(as_text=True).replace("1000", "1,000"),
      "admin paneli açılır (1000 göstəricisi ilə)")

section("6. YEKUN")
for term in ["7 dəqiqə", "ssenari", "suallar", "təhvil"]:
    check(term in page.lower(), f"səhifədə var: {term}")
check("yoxlama_11.py" in page or "yoxlama_11" in page, "səhifə validator adını göstərir")
check("tam_yukleme_yoxlama_11.sh" in readme, "README tam yoxlama əmrini göstərir")

print("\n" + "=" * 72)
print(f"YEKUN NƏTİCƏ: {passed} PASS, {failed} FAIL")
print("=" * 72)
if failed:
    print("Yuxarıdakı [FAIL] sətirlərini düzəldin və yenidən işlədin.")
    sys.exit(1)
print("DƏRS 11 HAZIRDIR: bir komanda ilə direktor təqdimatı başladılır.")
sys.exit(0)
