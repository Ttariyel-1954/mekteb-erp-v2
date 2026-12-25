#!/usr/bin/env python3
"""Dərs 03 — Flask tətbiqinin əsası üçün yoxlama.

İstifadə:
    cd ~/mekteb-erp
    .venv/bin/python scripts/yoxlama_03.py

Validator yalnız oxuyur; baza məlumatını dəyişmir.
"""

from pathlib import Path
from importlib.metadata import version, PackageNotFoundError
import hashlib
import os
import re
import stat
import sys

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))

passed = 0
failed = 0


def section(title):
    print("\n" + title)
    print("-" * len(title))


def check(condition, message):
    global passed, failed
    if condition:
        passed += 1
        print(f"  [PASS] {message}")
    else:
        failed += 1
        print(f"  [FAIL] {message}")
    return bool(condition)


def token_from(html_text):
    match = re.search(r'name="csrf_token"\s+value="([^"]+)"', html_text)
    return match.group(1) if match else None


def has_count(html_text, n):
    return f"Cəmi {n} nəticə" in html_text


print("=" * 72)
print("MƏKTƏB ERP — DƏRS 03 YOXLAMASI (Flask tətbiqinin əsası)")
print("=" * 72)

section("1. FAYLLAR VƏ MÜHİT")
FILES = [
    ".env", "README.md", "requirements.txt", "requirements.lock",
    "app/__init__.py", "app/db.py", "app/decorators.py", "app/auth.py",
    "app/main.py", "app/students.py",
    "app/templates/base.html", "app/templates/login.html",
    "app/templates/dashboard.html", "app/templates/students/list.html",
    "app/templates/errors/400.html", "app/templates/errors/403.html",
    "app/templates/errors/404.html", "app/templates/errors/500.html",
    "app/static/app.css", "app/static/vendor/bootstrap.min.css",
    "app/static/vendor/bootstrap.bundle.min.js", "app/static/vendor/htmx.min.js",
]
missing = [name for name in FILES if not (ROOT / name).is_file()]
check(not missing, f"{len(FILES)} əsas fayl yerindədir")
for name in missing:
    print("    - yoxdur:", name)

mode = stat.S_IMODE(os.stat(ROOT / ".env").st_mode) if (ROOT / ".env").is_file() else 0
check(mode == 0o600, f".env hüququ 600-dür (indi {oct(mode)})")
env_text = (ROOT / ".env").read_text(encoding="utf-8") if (ROOT / ".env").is_file() else ""
check("SECRET_KEY=" in env_text and "dev-secret-change-me" not in env_text,
      "SECRET_KEY .env-də real dəyərdir")
check("DB_PASSWORD=" in env_text, ".env-də DB_PASSWORD var")

section("2. PYTHON PAKETLƏRİ VƏ SİNTAKSİS")
for name in ["flask", "werkzeug", "jinja2", "psycopg", "psycopg-pool",
             "python-dotenv", "gunicorn"]:
    try:
        check(True, f"{name} {version(name)}")
    except PackageNotFoundError:
        check(False, f"{name} tapılmadı")

import py_compile
try:
    for pyfile in sorted((ROOT / "app").glob("*.py")):
        py_compile.compile(str(pyfile), doraise=True)
    check(True, f"{len(list((ROOT / 'app').glob('*.py')))} app modulu kompilyasiya olunur")
except Exception as exc:
    check(False, f"py_compile xətası: {exc}")

expected_hashes = {
    "app/static/vendor/bootstrap.min.css":
        "3c8f27e6009ccfd710a905e6dcf12d0ee3c6f2ac7da05b0572d3e0d12e736fc8",
    "app/static/vendor/bootstrap.bundle.min.js":
        "0833b2e9c3a26c258476c46266e6877fc75218625162e0460be9a3a098a61c6c",
    "app/static/vendor/htmx.min.js":
        "e209dda5c8235479f3166defc7750e1dbcd5a5c1808b7792fc2e6733768fb447",
}
for path, digest in expected_hashes.items():
    got = hashlib.sha256((ROOT / path).read_bytes()).hexdigest() if (ROOT / path).is_file() else ""
    check(got == digest, f"{Path(path).name} SHA-256 düzgündür")

section("3. APP FACTORY VƏ DB HOVUZU")
try:
    from app import create_app
    from app import db
    from app.decorators import permission_required
    app = create_app({"TESTING": True})
    check(True, "create_app() uğurla işlədi")
except Exception as exc:
    check(False, f"create_app() xətası: {exc}")
    print("\n" + "=" * 72)
    print(f"YEKUN NƏTİCƏ: {passed} PASS, {failed} FAIL")
    print("=" * 72)
    sys.exit(1)

check(app.config.get("SECRET_KEY") not in (None, "", "dev-secret-change-me"),
      "app.config SECRET_KEY .env-dən götürülüb")
check(app.config.get("DB_NAME") == "mekteb_erp", "app.config DB_NAME=mekteb_erp")
check(app.config.get("DB_USER") == "mekteb_app", "app.config DB_USER=mekteb_app")
check(app.config.get("SESSION_COOKIE_HTTPONLY") is True, "session HttpOnly aktivdir")
check(app.config.get("SESSION_COOKIE_SAMESITE") == "Lax", "session SameSite=Lax")

endpoints = {r.endpoint for r in app.url_map.iter_rules()}
for ep in ["auth.login", "auth.logout", "main.dashboard", "main.health",
           "students.list_students", "static"]:
    check(ep in endpoints, f"endpoint mövcuddur: {ep}")
rules = {r.rule: r for r in app.url_map.iter_rules()}
check(rules.get("/login") is not None and {"GET", "POST"} <= rules["/login"].methods,
      "/login GET və POST qəbul edir")
check(rules.get("/logout") is not None and "POST" in rules["/logout"].methods,
      "/logout POST qəbul edir")
check("/students/" in rules, "/students/ route mövcuddur")
check("/health" in rules, "/health route mövcuddur")

with app.app_context():
    try:
        one = db.query("SELECT 1 AS ok", one=True)
        check(bool(one and one["ok"]), "db.query SELECT 1 -> 1")
        who = db.query("SELECT current_user AS u, current_database() AS d", one=True)
        check(who["u"] == "mekteb_app", f"DB bağlantısı mekteb_app ilədir: {who['u']}")
        check(who["d"] == "mekteb_erp", f"DB adı mekteb_erp-dir: {who['d']}")
        n = db.query("SELECT count(*) AS n FROM mekteb.students", one=True)["n"]
        check(n == 1000, f"şagird sayı 1000 (faktiki {n})")
        n = db.query("SELECT count(*) AS n FROM mekteb.teachers", one=True)["n"]
        check(n == 64, f"müəllim sayı 64 (faktiki {n})")
        n = db.query("SELECT count(*) AS n FROM mekteb.classes", one=True)["n"]
        check(n == 40, f"sinif sayı 40 (faktiki {n})")
        n = db.query("SELECT count(*) AS n FROM mekteb.timetable_entries", one=True)["n"]
        check(n == 1131, f"dərs cədvəli sətri sayı 1131 (faktiki {n})")
        n = db.query(
            "SELECT count(*) AS n FROM mekteb.students "
            "WHERE last_name ILIKE %s OR first_name ILIKE %s OR national_id ILIKE %s",
            ("%Məmməd%", "%Məmməd%", "%Məmməd%"), one=True)["n"]
        check(n == 50, f"parametrli sorğu 50 nəticə verir (faktiki {n})")
    except Exception as exc:
        check(False, f"DB yoxlaması xətası: {exc}")

# Test-only route: permission_required dekoratorunu yoxlamaq üçün.
@app.route("/_validator_private")
@permission_required("users.manage")
def _validator_private():
    return "GİZLİ"

section("4. HTTP, CSRF, LOGIN VƏ COOKIE")
with app.test_client() as client:
    r = client.get("/", follow_redirects=False)
    check(r.status_code == 302 and "/login" in r.headers.get("Location", ""),
          "girişsiz / -> /login-ə 302")
    check("next=" in r.headers.get("Location", ""), "login yönləndirməsində next var")

    check(client.get("/health").status_code == 200,
          "girişsiz /health 200")
    r = client.get("/students/", follow_redirects=False)
    check(r.status_code == 302 and "/login" in r.headers.get("Location", ""),
          "girişsiz /students/ -> login-ə 302")
    r = client.get("/login")
    token = token_from(r.get_data(as_text=True))
    check(r.status_code == 200 and token is not None, "login səhifəsi 200 + CSRF tokeni")
    cookie = r.headers.get("Set-Cookie", "")
    check("HttpOnly" in cookie and "SameSite=Lax" in cookie,
          "session cookie HttpOnly + SameSite=Lax")

    r = client.post("/login", data={"username": "admin", "password": "DemoPass123!"})
    check(r.status_code == 400, "CSRF tokeni olmadan POST /login -> 400")

    r = client.get("/login")
    token = token_from(r.get_data(as_text=True))
    r = client.post("/login", data={"username": "admin", "password": "DemoPass123!",
                                     "csrf_token": "yanlisdir"})
    check(r.status_code == 400, "səhv CSRF tokeni -> 400")

    r = client.post("/login", data={"username": "admin", "password": "SOYVARDIR",
                                     "csrf_token": token})
    check(r.status_code == 200 and "parol səhvdir" in r.get_data(as_text=True),
          "yanlış parol -> 200 + xəta mesajı")

    r = client.post("/login", data={"username": "admin", "password": "DemoPass123!",
                                     "csrf_token": token})
    check(r.status_code == 302 and r.headers.get("Location") == "/",
          "admin ilə login -> 302 /")
    with client.session_transaction() as sess:
        check(sess.get("user_id") == 1, "sessiyada admin user_id saxlanılıb")

    r = client.get("/")
    body = r.get_data(as_text=True)
    check(r.status_code == 200, "admin ilə dashboard 200")
    check("1000" in body and "Sistem Administratoru" in body,
          "dashboard-da 1000 və admin adı görünür")
    check("Məktəb ERP" in body, "navbar brand görünür")
    check(('href="/teachers/"' in body) == ('teachers.list_teachers' in endpoints) and
          ('href="/classes/"' in body) == ('classes.list_classes' in endpoints),
          "müəllim/sinif linkləri mövcud endpoint-lərə uyğundur")

    r = client.get("/login")
    check(r.status_code == 302 and r.headers.get("Location") == "/",
          "girişli halda /login -> / 302")

    r = client.get("/students/")
    check(r.status_code == 200 and has_count(r.get_data(as_text=True), 1000),
          "/students/ 200, Cəmi 1000 nəticə")
    check(("Yeni şagird" in r.get_data(as_text=True)) ==
          ("students.student_new" in endpoints),
          "‘Yeni şagird’ düyməsi endpoint varsa görünür")

    for label, qs, n in [
        ("axtarış Məmməd", {"q": "Məmməd"}, 50),
        ("sinif filtiri class_id=1", {"class_id": "1"}, 25),
        ("status=active", {"status": "active"}, 1000),
        ("boş sinif filtri", {"class_id": "9999"}, 0),
    ]:
        r = client.get("/students/", query_string=qs)
        check(r.status_code == 200 and has_count(r.get_data(as_text=True), n),
              f"{label}: 200, Cəmi {n} nəticə")
    r = client.get("/students/", query_string={"q": "' OR 1=1 --"})
    check(r.status_code == 200 and has_count(r.get_data(as_text=True), 0),
          "SQL injection cəhdi nəticəsizdir (parametrli sorğu)")

    r = client.get("/students/", query_string={"page": "2"})
    check(r.status_code == 200 and "2 / 40" in r.get_data(as_text=True),
          "page=2 -> 2 / 40")
    r = client.get("/students/", query_string={"page": "abc"})
    check(r.status_code == 200 and "1 / 40" in r.get_data(as_text=True),
          "page=abc -> səhifə 1")
    r = client.get("/students/", query_string={"class_id": "9999"})
    check("Uyğun şagird tapılmadı." in r.get_data(as_text=True),
          "nəticə yoxdursa mesaj görünür")

    r = client.get("/health")
    data = r.get_json(silent=True) or {}
    check(r.status_code == 200 and data.get("status") == "ok" and data.get("db") is True,
          "/health -> 200, status=ok, db=true")

    for path in ["/static/app.css", "/static/vendor/bootstrap.min.css",
                 "/static/vendor/bootstrap.bundle.min.js"]:
        r = client.get(path)
        check(r.status_code == 200, f"{path} 200")

    r = client.get("/_validator_private")
    check(r.status_code == 200, "admin qadağan icazə route-una çatır (200)")

    r = client.get("/no-such-address")
    check(r.status_code == 404 and "Səhifə tapılmadı" in r.get_data(as_text=True),
          "naməlum URL -> 404 səhifəsi")

    body = client.get("/").get_data(as_text=True)
    tok = token_from(body)
    check(tok is not None, "dashboard-da logout CSRF tokeni var")
    r = client.post("/logout", data={"csrf_token": tok})
    check(r.status_code == 302 and r.headers.get("Location") == "/login",
          "logout -> 302 /login")
    with client.session_transaction() as sess:
        check("user_id" not in sess, "logout sessiyadan user_id-ni silir")
    r = client.get("/students/", follow_redirects=False)
    check(r.status_code == 302 and "/login" in r.headers.get("Location", ""),
          "logoutdan sonra /students/ -> login")

section("5. ROL İCAZƏSİ")
with app.test_client() as anon:
    r = anon.get("/_validator_private", follow_redirects=False)
    check(r.status_code == 302, "icazəli route girişsiz -> 302 login")
    r = anon.post("/logout")
    check(r.status_code == 400, "CSRF-siz logout -> 400")

with app.test_client() as teacher:
    r = teacher.get("/login")
    token = token_from(r.get_data(as_text=True))
    r = teacher.post("/login", data={"username": "muellim01", "password": "DemoPass123!",
                                      "csrf_token": token})
    check(r.status_code == 302, "muellim01 ilə login -> 302")
    r = teacher.get("/students/")
    check(r.status_code == 200 and has_count(r.get_data(as_text=True), 1000),
          "müəllim students.view icazəsi ilə siyahını görür")
    r = teacher.get("/_validator_private")
    check(r.status_code == 403, "müəllim users.manage icazəsi olmayan route-a 403 alır")

print("\n" + "=" * 72)
print(f"YEKUN NƏTİCƏ: {passed} PASS, {failed} FAIL")
print("=" * 72)
if failed:
    print("Yuxarıdakı [FAIL] sətirlərini düzəldin və skripti yenidən işlədin.")
    sys.exit(1)
print("HƏR ŞEY HAZIRDIR: Dərs 03-ün əsas Flask tətbiqi Mac-da işləyir.")
sys.exit(0)
