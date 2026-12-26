#!/usr/bin/env python3
"""Dərs 06 — Mac-da istehsal sınağı (Gunicorn) validatoru.

İstifadə:
    cd ~/mekteb-erp
    .venv/bin/python scripts/yoxlama_06.py

Validator Gunicorn-u 127.0.0.1:8000-də özü başladır, HTTP sınaqlarını edir
və sonda serveri dayandırır. 8000 portu işləkdirsə, əvvəlcə onu boşaldın.
"""

from pathlib import Path
from urllib.request import Request, build_opener, HTTPCookieProcessor, HTTPRedirectHandler, ProxyHandler, urlopen
from urllib.parse import urlencode, urlparse
from urllib.error import HTTPError, URLError
from http.cookiejar import CookieJar
from concurrent.futures import ThreadPoolExecutor
import json
import os
import re
import signal
import socket
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
BASE = "http://127.0.0.1:8000"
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


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def opener_with_jar(jar, no_redirect=False):
    handlers = [ProxyHandler({}), HTTPCookieProcessor(jar)]
    if no_redirect:
        handlers.append(NoRedirect())
    return build_opener(*handlers)


def request(opener, path, data=None, method=None):
    url = path if path.startswith("http") else BASE + path
    if data is not None and isinstance(data, dict):
        data = urlencode(data).encode()
    req = Request(url, data=data, method=method)
    try:
        r = opener.open(req, timeout=10)
        return r.status, r.headers, r.read().decode("utf-8", "replace"), r.geturl()
    except HTTPError as e:
        return e.code, e.headers, e.read().decode("utf-8", "replace"), e.geturl()


def token_of(html):
    m = re.search(r'name="csrf_token"\s+value="([^"]+)"', html)
    return m.group(1) if m else None


def port_open():
    s = socket.socket()
    s.settimeout(0.5)
    try:
        return s.connect_ex(("127.0.0.1", 8000)) == 0
    finally:
        s.close()


print("=" * 72)
print("MƏKTƏB ERP — DƏRS 06 YOXLAMASI (Gunicorn / wsgi.py / curl)")
print("=" * 72)

section("1. FAYLLAR VƏ STATİK QURULUŞ")
for f in ["wsgi.py", "gunicorn.conf.py", "scripts/yoxlama_06.py",
          "scripts/tam_yukleme_yoxlama_06.sh", "dersler/ders_06.html",
          "docs/ders06_gunicorn_qeydləri.md"]:
    check((ROOT / f).is_file(), f"fayl var: {f}")

page = (ROOT / "dersler/ders_06.html").read_text(encoding="utf-8")
check(len(page.splitlines()) >= 1700, f"Dərs 06 səhifəsi 1700+ sətir (faktiki {len(page.splitlines())})")
check(page.count('class="tests"') == 10, "səhifədə 10 test bloku var")
q_counts = [len(re.findall(r"<li>", m.group(1).split("<details>")[0]))
            for m in re.finditer(r'<div class="tests">(.*?)</div>', page, re.S)]
check(len(q_counts) == 10 and all(q == 5 for q in q_counts),
      f"hər mərhələdə 5 sual, cəmi 50 (faktiki {sum(q_counts)})")
for needle in ["wsgi.py", "gunicorn.conf.py", "curl", "csrf", "worker"]:
    check(needle.lower() in page.lower(), f"səhifədə anlayış var: {needle}")
index = (ROOT / "dersler/index.html").read_text(encoding="utf-8")
check('href="ders_06.html"' in index and "Dərs 06 · hazır" in index,
      "index-də Dərs 06 kartı hazırdır")
d5 = (ROOT / "dersler/ders_05.html").read_text(encoding="utf-8")
check('href="ders_06.html"' in d5, "Dərs 05-dən Dərs 06-ya link var")
readme = (ROOT / "README.md").read_text(encoding="utf-8")
check("Dərs 06" in readme, "README Dərs 06-nı qeyd edir")

section("2. WSGI VƏ GUNİCORN KONFİQURASİYASI")
try:
    from wsgi import application
    check(True, "wsgi:application import olunur")
    check(application.name == "app", f"application.name = app (faktiki {application.name})")
    check(len(list(application.url_map.iter_rules())) == 19, "application-da 19 route var")
    check(sorted(application.blueprints) == ["auth", "classes", "main", "students", "teachers", "timetable"],
          "6 blueprint: auth, main, students, teachers, classes, timetable")
except Exception as exc:
    check(False, f"wsgi import xətası: {exc}")

try:
    import runpy
    c = runpy.run_path("gunicorn.conf.py")
    check(c.get("bind") == "127.0.0.1:8000", "bind = 127.0.0.1:8000")
    check(c.get("workers") == 2, "workers = 2")
    check(c.get("worker_class") == "sync", "worker_class = sync")
    check(c.get("accesslog") == "-" and c.get("errorlog") == "-", "accesslog/errorlog terminala")
    check(c.get("timeout") == 30, "timeout = 30")
except Exception as exc:
    check(False, f"gunicorn.conf.py oxunmur: {exc}")

gbin = str(Path(sys.executable).with_name("gunicorn"))
r = subprocess.run([gbin, "--check-config", "-c", "gunicorn.conf.py", "wsgi:application"],
                   cwd=ROOT, text=True, capture_output=True)
check(r.returncode == 0, "gunicorn --check-config xətasızdır")

check(not port_open(), "testdən əvvəl 8000 portu boşdur")
if port_open():
    print("  8000 portu işləyir. Əvvəlcə köhnə Gunicorn-u dayandırın.")
    print(f"\nYEKUN NƏTİCƏ: {passed} PASS, {failed} FAIL")
    sys.exit(1)

# Gunicorn-u validator özü başladır.
log_path = tempfile.mktemp(prefix="mekteb_d06_", suffix=".log")
log_file = open(log_path, "wb")
proc = None
jar = CookieJar()
opener = opener_with_jar(jar)
opener_stop = opener_with_jar(jar, no_redirect=True)
try:
    proc = subprocess.Popen([gbin, "-c", "gunicorn.conf.py", "wsgi:application"],
                            cwd=ROOT, stdout=log_file, stderr=subprocess.STDOUT,
                            start_new_session=True)
    ready = False
    for _ in range(80):
        if proc.poll() is not None:
            break
        try:
            with urlopen(BASE + "/health", timeout=1) as r:
                if r.status == 200:
                    ready = True
                    break
        except Exception:
            time.sleep(0.25)
    check(ready, "Gunicorn 127.0.0.1:8000-də hazırdır")

    if ready:
        section("3. HTTP STATUS, BAŞLIQ VƏ HEALTH")
        code, headers, body, _ = request(opener, "/health")
        data = json.loads(body)
        check(code == 200, "/health 200")
        check(data == {"status": "ok", "db": True}, f"/health JSON: {data}")
        check("gunicorn" in headers.get("Server", "").lower(), "Server: gunicorn başlığı")
        code, h, b, _ = request(opener_stop, "/")
        check(code == 302 and "/login" in h.get("Location", ""), "girişsiz / -> 302 login")
        check("next=" in h.get("Location", ""), "yönləndirmədə next parametri var")
        for path, want in [("/login", 200), ("/students/", 302), ("/timetable/", 302),
                           ("/static/app.css", 200), ("/static/vendor/htmx.min.js", 200),
                           ("/yoxdur-bu-url", 404)]:
            code, h, b, _ = request(opener_stop, path)
            check(code == want, f"girişsiz {path} -> {want} (faktiki {code})")
        code, h, b, _ = request(opener, "/static/app.css")
        check("text/css" in h.get("Content-Type", ""), "app.css Content-Type text/css")
        code, h, b, _ = request(opener, "/logout", data=b"", method="GET")
        check(code == 405, "GET /logout -> 405 (yalnız POST)")

        section("4. LOGIN, CSRF VƏ COOKIE JAR")
        code, h, body, _ = request(opener, "/login")
        tok = token_of(body)
        check(code == 200 and bool(tok), "login səhifəsi və CSRF tokeni")
        code, h, body, _ = request(opener, "/login", data={"username": "admin", "password": "wrong", "csrf_token": tok})
        check(code == 200 and "səhvdir" in body, "səhv parol -> 200 + mesaj")
        code, h, body, _ = request(opener, "/login", data={"username": "admin", "password": "wrong"})
        check(code == 400, "CSRF-siz POST -> 400")

        # Token login-dən sonra dəyişir; yenidən login səhifəsindən alaq.
        code, h, body, _ = request(opener, "/login")
        tok = token_of(body)
        code, h, body, url = request(opener, "/login", data={"username": "admin", "password": "DemoPass123!", "csrf_token": tok})
        check(code == 200 and url == BASE + "/", "admin login -> 302 /, sonra dashboard 200")
        check("Sistem Administratoru" in body and "1000" in body, "dashboard admin adı və 1000")
        setcookies = h.get_all("Set-Cookie") or []
        check(any("HttpOnly" in x and "SameSite=Lax" in x for x in setcookies), "session cookie HttpOnly + SameSite=Lax")
        check(len(list(jar)) >= 1, "cookie jar-da sessiya cookie-si var")

        section("5. GİRİŞLİ SƏHİFƏLƏR")
        code, h, body, _ = request(opener, "/students/?q=M%C9%99mm%C9%99d")
        check(code == 200 and "Cəmi 50 nəticə" in body, "q=Məmməd -> 50 nəticə")
        code, h, body, _ = request(opener, "/timetable/?view=class&class_id=16&day=5")
        pills = re.findall(r'summary-pill[^<]*<span[^<]*</span><b>(\d+)</b>', body)
        check(code == 200 and pills == ["26", "26", "14"], f"7D cümə göstəriciləri 26/26/14 ({pills})")
        code, h, body, _ = request(opener, "/timetable/grid?view=class&class_id=16&day=5")
        check(code == 200 and 'id="schedule"' in body and "<html" not in body.lower(),
              "/timetable/grid qismən HTML qaytarır")
        code, h, body, _ = request(opener, "/students/new")
        check(code == 200 and 'name="csrf_token"' in body, "/students/new adminə açılır")
        code, h, body, _ = request(opener, "/timetable/new")
        check(code == 200, "/timetable/new adminə açılır")

        section("6. WORKER-LƏR VƏ YÜKLƏMƏ")
        try:
            kids = subprocess.run(["pgrep", "-P", str(proc.pid)], text=True,
                                  capture_output=True, timeout=5).stdout.split()
            check(len(kids) == 2, f"master-in 2 worker-u var (faktiki {len(kids)})")
        except Exception as exc:
            check(False, f"worker yoxlaması xətası: {exc}")

        def hit(_):
            try:
                with urlopen(BASE + "/health", timeout=5) as r:
                    return r.status
            except Exception:
                return 0

        with ThreadPoolExecutor(max_workers=10) as ex:
            statuses = list(ex.map(hit, range(40)))
        check(len(statuses) == 40 and all(x == 200 for x in statuses),
              "40 paralel /health sorğusu -> hamısı 200")

        section("7. COOKIE İLƏ LOGOUT VƏ YENİDƏN GİRİŞSİZ")
        code, h, body, _ = request(opener, "/")
        newtok = token_of(body)
        check(bool(newtok), "dashboard-da logout CSRF tokeni var")
        code, h, body, _ = request(opener_stop, "/logout", data={"csrf_token": newtok})
        check(code == 302 and h.get("Location") == "/login", "logout -> 302 /login")
        code, h, body, _ = request(opener_stop, "/students/")
        check(code == 302 and "/login" in h.get("Location", ""), "logout-dan sonra /students/ -> login")
finally:
    if proc is not None:
        try:
            os.killpg(proc.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        try:
            proc.wait(timeout=15)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            proc.wait(timeout=5)
    log_file.close()

time.sleep(0.5)
check(not port_open(), "validator-dan sonra 8000 portu bağlıdır")
log = Path(log_path).read_text(errors="replace")
check("Starting gunicorn" in log, "log: Starting gunicorn")
check("Listening at: http://127.0.0.1:8000" in log, "log: Listening at 127.0.0.1:8000")
check("Using worker: sync" in log, "log: Using worker: sync")
check(log.count("Booting worker with pid") == 2, "log: 2 worker booted")
check('"GET /health HTTP/1.1" 200' in log, "access log: GET /health 200")
os.unlink(log_path)

print("\n" + "=" * 72)
print(f"YEKUN NƏTİCƏ: {passed} PASS, {failed} FAIL")
print("=" * 72)
if failed:
    print("Yuxarıdakı [FAIL] sətirlərini düzəldin və skripti yenidən işlədin.")
    sys.exit(1)
print("HƏR ŞEY HAZIRDIR: Dərs 06 — Gunicorn ilə Mac istehsal sınağı işləyir.")
sys.exit(0)
