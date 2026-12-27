#!/usr/bin/env python3
"""Dərs 10 — Real API validatoru.

Flask test client ilə 401/200/400 sərhədlərini, /me /stats /students
endpoint-lərini, route sayını, React Canlı API səhifəsini və build-i yoxlayır.
"""
from pathlib import Path
import json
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
print("MƏKTƏB ERP — DƏRS 10 YOXLAMASI (Real API + React)")
print("=" * 72)

section("1. FAYLLAR VƏ SƏHİFƏ")
files = [
    "app/api.py", "dersler/ders_10.html", "docs/ders10_api.md",
    "frontend_demo/src/api.ts", "frontend_demo/src/pages/LiveApi.tsx",
    "frontend_demo/scripts/smoke_api.mjs", "docs/screenshots/demo_api.png",
    "scripts/yoxlama_10.py", "scripts/tam_yukleme_yoxlama_10.sh",
]
for f in files:
    check((ROOT / f).is_file(), f"fayl var: {f}")

page = (ROOT / "dersler/ders_10.html").read_text(encoding="utf-8")
lines = len(page.splitlines())
check(lines >= 1500, f"səhifə 1500+ sətir (faktiki {lines})")
for sid in ["giris", "qaydalar"] + [f"m{i}" for i in range(10)] + ["elave-a", "sozluk"]:
    check(f'id="{sid}"' in page, f"bölmə var: {sid}")
check(page.count('class="tests"') == 10, "10 test bloku var")
qc = [len(re.findall(r"<li>", m.group(1).split("<details>")[0]))
      for m in re.finditer(r'<div class="tests">(.*?)</div>', page, re.S)]
check(len(qc) == 10 and all(n == 5 for n in qc), f"10×5 = 50 sual (faktiki {sum(qc)})")
for term in ["/api/v1/me", "/api/v1/stats", "/api/v1/students",
             "401", "CSRF", "ApiUnauthorizedError", "Canlı API"]:
    check(term in page, f"səhifədə mövzu: {term}")

ip = (ROOT / "dersler/index.html").read_text(encoding="utf-8")
check('href="ders_10.html"' in ip and "Dərs 10 · hazır" in ip, "index-də Dərs 10 kartı hazırdır")
d9 = (ROOT / "dersler/ders_09.html").read_text(encoding="utf-8")
check('href="ders_10.html"' in d9, "Dərs 09-dan Dərs 10-a link var")
readme = (ROOT / "README.md").read_text(encoding="utf-8")
check("Dərs 10" in readme, "README Dərs 10-u qeyd edir")

section("2. API-İN ARXİTEKTURASI")
from app import create_app

app = create_app({"TESTING": True})
rules = list(app.url_map.iter_rules())
core = [r for r in rules if not r.rule.startswith("/api/")]
api = [r for r in rules if r.rule.startswith("/api/")]
check(len(core) == 19, f"19 HTML/əsas route qalıb (faktiki {len(core)})")
check(len(api) == 3, f"3 API route var (faktiki {len(api)})")
check(len(rules) == 22, f"ümumi 22 route (faktiki {len(rules)})")
for path in ["/api/v1/me", "/api/v1/stats", "/api/v1/students"]:
    check(path in [r.rule for r in api], f"endpoint var: {path}")

api_src = (ROOT / "app/api.py").read_text(encoding="utf-8")
for token in ["api_bp", "api_login_required", "auth_required", "forbidden",
              "students.view", "ILIKE", "LIMIT %s OFFSET %s", "MAX_PER_PAGE", "no-store"]:
    check(token in api_src, f"api.py-də var: {token}")
init_src = (ROOT / "app/__init__.py").read_text(encoding="utf-8")
check("from .api import api_bp" in init_src and "register_blueprint(api_bp)" in init_src,
      "api blueprint app-ə qeydiyyatdan keçib")

section("3. AUTENTİFİKASİYA VƏ JSON CAVABLARI")
c = app.test_client()
for p in ["/api/v1/me", "/api/v1/stats", "/api/v1/students"]:
    r = c.get(p)
    check(r.status_code == 401, f"anonim {p} → 401 (faktiki {r.status_code})")
    check((r.headers.get("Content-Type") or "").startswith("application/json"),
          f"anonim {p} → application/json")
    check(isinstance(r.get_json(silent=True), dict), f"anonim {p} → JSON obyekt")

login_html = c.get("/login").get_data(as_text=True)
m = re.search(r'name="csrf_token" value="([^"]+)"', login_html)
check(bool(m), "login səhifəsində CSRF token var")
r = c.post("/login", data={"username": "admin", "password": "DemoPass123!", "csrf_token": m.group(1) if m else ""})
check(r.status_code == 302, "admin login → 302")

r = c.get("/api/v1/me")
jme = r.get_json() or {}
check(r.status_code == 200 and jme.get("user", {}).get("username") == "admin",
      "/me → 200, username admin")
check("students.view" in jme.get("user", {}).get("permissions", []),
      "/me → students.view icazəsi var")
check("password" not in json.dumps(jme).lower(), "/me cavabında parol yoxdur")
check(r.headers.get("Cache-Control") == "no-store", "API cavabı no-store-dur")

r = c.get("/api/v1/stats")
stats = (r.get_json() or {}).get("stats", {})
expected = {"students": 1000, "teachers": 64, "classes": 40, "guardians": 2000, "timetable": 1131}
check(r.status_code == 200 and stats == expected, "/stats → 5 gözlənilən say")

section("4. STUDENTS: AXTARIŞ, FİLTR, SƏHİFƏLƏMƏ, VALİDASİYA")
r = c.get("/api/v1/students?per_page=5")
j = r.get_json() or {}
check(r.status_code == 200, "/students → 200")
check(j.get("total") == 1000 and len(j.get("items", [])) == 5 and j.get("pages") == 200,
      "/students?per_page=5 → total 1000, 5 item, 200 səhifə")
item = (j.get("items") or [{}])[0]
for k in ["id", "first_name", "last_name", "national_id", "status", "email", "class_name"]:
    check(k in item, f"students item-də açar: {k}")

j = c.get("/api/v1/students?q=Məmməd&per_page=50").get_json() or {}
check(j.get("total") == 50 and len(j.get("items", [])) == 50,
      "q=Məmməd → total 50")
j2 = c.get("/api/v1/students?q=Məmməd&page=2&per_page=5").get_json() or {}
check(j2.get("page") == 2 and len(j2.get("items", [])) == 5, "səhifə 2 → 5 item")
check(j2.get("total") == 50 and j2.get("pages") == 10, "səhifə 2 meta: total 50, pages 10")
j = c.get("/api/v1/students?per_page=1000").get_json() or {}
check(j.get("per_page") == 50 and len(j.get("items", [])) == 50, "per_page 1000 → 50-də kəsilir")
r = c.get("/api/v1/students?status=xxx")
check(r.status_code == 400 and (r.get_json() or {}).get("error") == "validation",
      "yanlış status → 400 validation")
r = c.get("/api/v1/students?class_id=16&per_page=50")
j = r.get_json() or {}
check(r.status_code == 200 and j.get("total", 0) > 0, "class_id=16 filtri işləyir")
check(all(i.get("class_name") == "7D" for i in j.get("items", [])), "class_id=16 → bütün nəticələr 7D")
r = c.get("/api/v1/students?q=" + "a" * 100)
check(r.status_code == 400, "80 simvoldan uzun q → 400")

section("5. REACT CANLI API SƏHİFƏSİ")
appsrc = (ROOT / "frontend_demo/src/App.tsx").read_text(encoding="utf-8")
typesrc = (ROOT / "frontend_demo/src/types.ts").read_text(encoding="utf-8")
check('"api"' in typesrc, "PageId-yə api əlavə olunub")
check("LiveApi" in appsrc and "<LiveApi />" in appsrc, "App.tsx Canlı API səhifəsini göstərir")
check("Canlı API" in appsrc, "naviqasiyada Canlı API var")
apisrc = (ROOT / "frontend_demo/src/api.ts").read_text(encoding="utf-8")
for token in ["ApiUnauthorizedError", "response.status === 401", "credentials: \"same-origin\"",
              "application/json", "export async function apiGet"]:
    check(token in apisrc, f"api.ts-də var: {token}")
live = (ROOT / "frontend_demo/src/pages/LiveApi.tsx").read_text(encoding="utf-8")
for token in ["type Phase", "apiGet<{ user: LiveUser }>(\"/api/v1/me\")", "phase === \"unauth\"",
              "Giriş səhifəsinə keç", "nextPath", "/api/v1/students", "next"]:
    check(token in live or token == "next" and 'nextPath' in live, f"LiveApi.tsx-də var: {token}")
login = (ROOT / "app/templates/login.html").read_text(encoding="utf-8")
check('<form method="post" class="auth-form">' in login, "login forması next query-ni saxlayır")
smoke = (ROOT / "frontend_demo/scripts/smoke.mjs").read_text(encoding="utf-8")
check('count(), 8' in smoke, "smoke.mjs 8 naviqasiyanı gözləyir")

section("6. BUILD")
env = os.environ.copy()
if Path("/opt/homebrew/bin/node").exists():
    env["PATH"] = "/opt/homebrew/bin:" + env.get("PATH", "")
r = subprocess.run(["pnpm", "run", "build"], cwd=ROOT / "frontend_demo", env=env,
                   text=True, capture_output=True)
check(r.returncode == 0, "pnpm run build uğurludur")
if r.returncode != 0:
    print(r.stdout[-1500:])
    print(r.stderr[-1500:])
bundle_files = list((ROOT / "app/static/demo-app/assets").glob("*.js"))
bundle = bundle_files[0].read_text(encoding="utf-8") if bundle_files else ""
for term in ["Canlı API", "/api/v1/students", "Giriş səhifəsinə keç", "Read-only JSON API"]:
    check(term in bundle, f"bundle-da var: {term}")
check("/api/v1/me" in bundle and "/api/v1/stats" in bundle, "bundle API endpoint-lərini çağırır")
check("localStorage" in bundle and "mekteb-demo-students-v1" in bundle, "demo localStorage qalıb")

section("7. YEKUN")
for token in ["Read-only", "401", "403", "CSRF", "Canlı API"]:
    check(token.lower() in page.lower(), f"dərsdə izah olunub: {token}")
check((ROOT / "docs/screenshots/demo_api.png").stat().st_size > 20000, "demo_api screenshot var")
check("yoxlama_10.py" in page, "səhifə validator adını göstərir")

print("\n" + "=" * 72)
print(f"YEKUN NƏTİCƏ: {passed} PASS, {failed} FAIL")
print("=" * 72)
if failed:
    print("Yuxarıdakı [FAIL] sətirlərini düzəldin və yenidən işlədin.")
    sys.exit(1)
print("DƏRS 10 HAZIRDIR: React real Flask JSON API-dən oxuyur.")
sys.exit(0)
