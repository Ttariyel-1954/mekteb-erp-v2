#!/usr/bin/env python3
"""Dərs 09 — React + Vite + TypeScript frontend nümunəsi validatoru.

İstifadə:
    cd ~/mekteb-erp
    .venv/bin/python scripts/yoxlama_09.py

Validator faylları, build nəticəsini və səhifəni yoxlayır; sonra
`pnpm run build` işlədərək TypeScript + Vite buildini təzələyir.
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


def run(args, **kwargs):
    return subprocess.run(args, cwd=ROOT, text=True, capture_output=True, **kwargs)


print("=" * 72)
print("MƏKTƏB ERP — DƏRS 09 YOXLAMASI (React + Vite + TypeScript)")
print("=" * 72)

section("1. FAYLLAR")
files = [
    "dersler/ders_09.html", "docs/ders09_frontend.md",
    "frontend_demo/package.json", "frontend_demo/vite.config.ts",
    "frontend_demo/src/App.tsx", "frontend_demo/src/main.tsx",
    "frontend_demo/src/styles.css", "frontend_demo/src/hooks.ts",
    "frontend_demo/src/types.ts", "frontend_demo/src/data.ts",
    "frontend_demo/src/ui.tsx", "frontend_demo/src/modals.tsx",
    "frontend_demo/src/pages/Dashboard.tsx", "frontend_demo/src/pages/Students.tsx",
    "frontend_demo/src/pages/Teachers.tsx", "frontend_demo/src/pages/Classes.tsx",
    "frontend_demo/src/pages/Timetable.tsx", "frontend_demo/src/pages/Reports.tsx",
    "frontend_demo/src/pages/Settings.tsx", "frontend_demo/scripts/smoke.mjs",
    "app/static/demo-app/index.html", "scripts/yoxlama_09.py",
    "scripts/tam_yukleme_yoxlama_09.sh",
    "docs/screenshots/demo_dashboard.png", "docs/screenshots/demo_students.png",
    "docs/screenshots/demo_timetable.png", "docs/screenshots/demo_dark.png",
]
for f in files:
    check((ROOT / f).is_file(), f"fayl var: {f}")

section("2. DƏRS 09 SƏHİFƏSİ")
page = (ROOT / "dersler/ders_09.html").read_text(encoding="utf-8")
lines = len(page.splitlines())
check(lines >= 1700, f"səhifə 1700+ sətir (faktiki {lines})")
for sid in ["giris", "qaydalar"] + [f"m{i}" for i in range(10)] + ["elave-a", "sozluk"]:
    check(f'id="{sid}"' in page, f"bölmə var: {sid}")
check(page.count('class="tests"') == 10, "10 test bloku var")
qc = [len(re.findall(r"<li>", m.group(1).split("<details>")[0]))
      for m in re.finditer(r'<div class="tests">(.*?)</div>', page, re.S)]
check(len(qc) == 10 and all(n == 5 for n in qc), f"10×5 = 50 sual (faktiki {sum(qc)})")
for term in ["React", "Vite", "TypeScript", "pnpm", "localStorage",
             "Yeni şagird", "Dərs cədvəli", "CSV", "Playwright"]:
    check(term.lower() in page.lower(), f"səhifədə mövzu: {term}")
check(page.count('class="codeblock"') >= 18, f"kifayət qədər kod bloku ({page.count('class=\"codeblock\"')})")

ip = (ROOT / "dersler/index.html").read_text(encoding="utf-8")
check('href="ders_09.html"' in ip and "Dərs 09 · hazır" in ip, "index-də Dərs 09 kartı hazırdır")
d8 = (ROOT / "dersler/ders_08.html").read_text(encoding="utf-8")
check('href="ders_09.html"' in d8, "Dərs 08-dən Dərs 09-a link var")
readme = (ROOT / "README.md").read_text(encoding="utf-8")
check("Dərs 09" in readme, "README Dərs 09-u qeyd edir")
check("frontend_demo" in readme, "README frontend nümunəsinin qovluğunu göstərir")

section("3. REACT LAYİHƏSİ")
pkg = json.loads((ROOT / "frontend_demo/package.json").read_text(encoding="utf-8"))
deps = pkg.get("dependencies", {})
dev = pkg.get("devDependencies", {})
for name in ["react", "react-dom", "lucide-react"]:
    check(name in deps, f"dependency var: {name}")
for name in ["vite", "@vitejs/plugin-react", "typescript", "playwright-core"]:
    check(name in dev, f"devDependency var: {name}")
for name in ["dev", "build"]:
    check(name in pkg.get("scripts", {}), f"package.json script: {name}")
app = (ROOT / "frontend_demo/src/App.tsx").read_text(encoding="utf-8")
for token in ["saveStudent", "requestDeleteStudent", "saveLesson", "requestDeleteLesson",
              "exportStudents", "setTheme", "useStoredState", "ConfirmDialog"]:
    check(token in app, f"App.tsx-də var: {token}")
ctn = (ROOT / "frontend_demo/src/pages/Students.tsx").read_text(encoding="utf-8")
for token in ["Yeni şagird", "CSV ixrac et", "Bax", "Redaktə", "Sil", "Axtarış"]:
    check(token in ctn, f"Students.tsx-də var: {token}")
tsv = (ROOT / "frontend_demo/src/pages/Timetable.tsx").read_text(encoding="utf-8")
check("tt-empty" in tsv and "tt-lesson" in tsv, "Timetable.tsx boş xana + dərs düymələri var")
css = (ROOT / "frontend_demo/src/styles.css").read_text(encoding="utf-8")
check(':root[data-theme="dark"]' in css, "styles.css qaranlıq tema dəyişənləri var")
check("--font-display" in css and "--accent" in css, "styles.css dizayn dəyişənləri var")
vite = (ROOT / "frontend_demo/vite.config.ts").read_text(encoding="utf-8")
check('/static/demo-app/' in vite, "vite.config.ts build base yolu düzdür")

section("4. BUILD")
env = os.environ.copy()
if Path("/opt/homebrew/bin/node").exists():
    env["PATH"] = "/opt/homebrew/bin:" + env.get("PATH", "")
r = subprocess.run(["pnpm", "run", "build"], cwd=ROOT / "frontend_demo", env=env, text=True, capture_output=True)
check(r.returncode == 0, "pnpm run build uğurludur (tsc + vite)")
if r.returncode != 0:
    print(r.stdout[-2000:])
    print(r.stderr[-2000:])
else:
    print("    " + " | ".join(r.stdout.strip().splitlines()[-4:]))

build_root = ROOT / "app/static/demo-app"
check((build_root / "index.html").is_file(), "build edilmiş index.html var")
html = (build_root / "index.html").read_text(encoding="utf-8")
refs = re.findall(r'(?:src|href)="(/static/demo-app/[^"]+)"', html)
check(len(refs) >= 2, "index.html asset istinadları var")
for ref in refs:
    rel = ref.removeprefix("/static/")
    check((ROOT / "app/static" / rel).is_file(), f"asset mövcuddur: {ref}")
js_files = list((build_root / "assets").glob("*.js"))
css_files = list((build_root / "assets").glob("*.css"))
check(len(js_files) == 1 and len(css_files) == 1, "bir JS və bir CSS bundle var")
bundle = js_files[0].read_text(encoding="utf-8") if js_files else ""
for term in ["Yeni şagird", "Dərs cədvəli", "Bu xanada artıq dərs var",
             "Demo məlumatını sıfırla", "mekteb-erp-sagirdler.csv"]:
    check(term in bundle, f"bundle-da mətn var: {term}")
check("demo-app" in (ROOT / "app/templates/base.html").read_text(encoding="utf-8")
      and "demo-app" in (ROOT / "app/templates/login.html").read_text(encoding="utf-8"),
      "Flask login və sidebar-da demo linki var")

section("5. YEKUN")
for sig in ["days_until", "not needed"]:
    pass
check("10" in page and "50" in page, "səhifə 10 mərhələ / 50 sual iddiasını göstərir")
check("yoxlama_09.py" in page, "səhifə validator adını göstərir")
check("playwright" in (ROOT / "frontend_demo/package.json").read_text(encoding="utf-8").lower(),
      "Playwright devDependency kimi qeyd olunub")

print("\n" + "=" * 72)
print(f"YEKUN NƏTİCƏ: {passed} PASS, {failed} FAIL")
print("=" * 72)
if failed:
    print("Yuxarıdakı [FAIL] sətirlərini düzəldin və yenidən işlədin.")
    sys.exit(1)
print("DƏRS 09 HAZIRDIR: React + Vite + TypeScript frontend nümunəsi.")
sys.exit(0)
