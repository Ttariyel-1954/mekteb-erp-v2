#!/usr/bin/env python3
"""Dərs 01 — Məktəb ERP: Mac mühiti və layihə skeletinin yoxlanması.

İstifadə:
    cd ~/mekteb-erp
    .venv/bin/python scripts/yoxlama_01.py

DB-yə qoşulmur; yalnız mühiti, faylları, .venv-i və Git vəziyyətini yoxlayır.
"""

from pathlib import Path
from importlib.metadata import version, PackageNotFoundError
import os
import platform
import re
import shutil
import stat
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


def check(condition, message):
    global passed, failed
    if condition:
        passed += 1
        print(f"  [PASS] {message}")
    else:
        failed += 1
        print(f"  [FAIL] {message}")
    return bool(condition)


def run(cmd, timeout=25):
    try:
        return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=timeout)
    except FileNotFoundError:
        return subprocess.CompletedProcess(cmd, 127, "", "command not found")
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(cmd, 124, "", "timeout")


def git(*args, timeout=15):
    env = os.environ.copy()
    env["GIT_TERMINAL_PROMPT"] = "0"
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True,
                          timeout=timeout, env=env)


print("=" * 70)
print("MƏKTƏB ERP — DƏRS 01 YOXLAMASI (macOS, Mac-first)")
print("=" * 70)

section("1. PLATFORMA VƏ PYTHON")
check(platform.system() == "Darwin", f"macOS: {platform.system()} {platform.mac_ver()[0]}")
check(platform.machine() == "arm64", f"Apple Silicon arm64: {platform.machine()}")
check(sys.version_info >= (3, 14), f"Python {sys.version.split()[0]} (3.14+ lazımdır)")
check(Path(sys.prefix).resolve() == (ROOT / ".venv").resolve(),
      f"Python .venv-dən işləyir: {sys.prefix}")

section("2. MAC ALƏTLƏRİ")
r = run(["brew", "--version"])
check(r.returncode == 0, "Homebrew mövcuddur: " + (r.stdout.splitlines()[0] if r.stdout else "—"))
r = run(["git", "--version"])
check(r.returncode == 0, "Git: " + (r.stdout.strip() or "—"))
r = run(["psql", "--version"])
psql_text = (r.stdout + r.stderr).strip()
check(r.returncode == 0 and "18" in psql_text, "PostgreSQL client 18: " + psql_text)
r = run(["nginx", "-v"])
nginx_text = (r.stdout + r.stderr).strip()
check(r.returncode == 0, "Nginx: " + nginx_text)
r = run(["openssl", "version"])
check(r.returncode == 0, "OpenSSL: " + (r.stdout.strip() or "—"))
r = run(["uv", "--version"])
check(r.returncode == 0, "uv: " + (r.stdout.strip() or "—"))

section("3. POSTGRESQL SERVERİ")
r = run(["pg_isready"])
check(r.returncode == 0, "PostgreSQL qəbul edir: " + (r.stdout.strip() or r.stderr.strip()))
r = run(["brew", "services", "list"])
started = any(len(line.split()) >= 2 and line.split()[0] == "postgresql@18"
              and line.split()[1] == "started" for line in r.stdout.splitlines())
check(started, "brew xidməti: postgresql@18 started")
check(Path("/opt/homebrew/var/postgresql@18").is_dir(),
      "PostgreSQL data qovluğu: /opt/homebrew/var/postgresql@18")

section("4. LAYİHƏ STRUKTURU")
DIRS = [
    "app", "app/templates", "app/static", "app/static/vendor",
    "baza", "scripts", "deploy", "docs", "dersler", "dersler/assets",
    "backups", ".github/workflows",
]
missing_dirs = [d for d in DIRS if not (ROOT / d).is_dir()]
check(not missing_dirs, f"{len(DIRS)} əsas qovluq yerindədir")
for d in missing_dirs:
    print("    - yoxdur:", d)

check((ROOT / "dersler/assets/ders.css").is_file(), "dersler/assets/ders.css var")
check((ROOT / "dersler/assets/ders.js").is_file(), "dersler/assets/ders.js var")

section("5. VACİB FAYLLAR")
FILES = [
    "README.md", ".gitignore", "requirements.txt", "requirements.lock",
    ".env", ".env.example", "scripts/yoxlama_01.py",
    "scripts/tam_yukleme_yoxlama_01.sh",
    "dersler/index.html", "dersler/ders_01.html",
]
missing = [f for f in FILES if not (ROOT / f).is_file()]
check(not missing, f"{len(FILES)} vacib fayl yerindədir")
for name in missing:
    print("    - yoxdur:", name)

section("6. PYTHON PAKETLƏRİ")
expected_req = [
    "flask==3.1.3",
    "psycopg[binary]==3.3.10",
    "psycopg-pool==3.3.4",
    "python-dotenv==1.2.4",
    "gunicorn==27.0.1",
]
req_lines = [line.strip() for line in (ROOT / "requirements.txt").read_text().splitlines()
             if line.strip() and not line.startswith("#")]
check(req_lines == expected_req, "requirements.txt 5 əsas paketi göstərir")

locked = {}
for line in (ROOT / "requirements.lock").read_text().splitlines():
    if "==" in line:
        name, ver = line.strip().split("==", 1)
        locked[name.lower()] = ver
check(len(locked) >= 13, f"requirements.lock 13+ paket snapshot-u saxlayır ({len(locked)})")
lock_errors = []
for name, expected in locked.items():
    try:
        if version(name) != expected:
            lock_errors.append(f"{name}: {version(name)} != {expected}")
    except PackageNotFoundError:
        lock_errors.append(f"{name}: quraşdırılmayıb")
check(not lock_errors, "requirements.lock-dakı bütün versiyalar .venv-ə uyğundur")
for line in lock_errors[:8]:
    print("    -", line)

try:
    import flask, werkzeug, jinja2, markupsafe, itsdangerous, click, blinker
    import psycopg, psycopg_pool, dotenv, gunicorn
    check(True, "bütün əsas modullar import olunur")
except Exception as exc:
    check(False, f"import xətası: {exc}")

r = run(["uv", "pip", "check", "--python", str(ROOT / ".venv/bin/python")])
check(r.returncode == 0, "uv pip check uğurludur")

section("7. .env FAYLI")
env_text = (ROOT / ".env").read_text(encoding="utf-8")
env = {}
for line in env_text.splitlines():
    if "=" in line:
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
mode = stat.S_IMODE(os.stat(ROOT / ".env").st_mode)
check(mode == 0o600, f".env hüququ 600-dür (indi {oct(mode)})")
for key in ("APP_ENV", "APP_TIMEZONE", "DB_HOST", "DB_PORT", "DB_NAME",
            "DB_USER", "DB_PASSWORD", "SECRET_KEY"):
    check(key in env and bool(env[key]), f".env-də {key} var")
check(re.fullmatch(r"[0-9a-f]{64}", env.get("SECRET_KEY", "")) is not None,
      "SECRET_KEY 64 simvollu hex-dir")
check("CHANGE_ME" not in env_text, ".env-də CHANGE_ME yoxdur")
check(env.get("DB_NAME") == "mekteb_erp", "DB_NAME=mekteb_erp")
check(env.get("DB_USER") == "mekteb_app", "DB_USER=mekteb_app")
check("CHANGE_ME" in (ROOT / ".env.example").read_text(), ".env.example nümunədir")
check(env.get("SECRET_KEY") not in (ROOT / ".env.example").read_text(),
      "real SECRET_KEY .env.example-da təkrarlanmır")

r = git("check-ignore", "-q", ".env")
check(r.returncode == 0, "git check-ignore .env — fayl Git-dən gizlədilib")
r = git("ls-files", "--error-unmatch", ".env")
check(r.returncode != 0, ".env təqdim olunmayıb")
r = git("check-ignore", "-q", ".venv/test")
check(r.returncode == 0, ".venv/ Git-dən gizlədilib")
r = git("check-ignore", "-q", "backups/test.dump")
check(r.returncode == 0, "backups/*.dump Git-dən gizlədilib")
r = git("check-ignore", "-q", ".env.example")
check(r.returncode != 0, ".env.example Git-dən gizlədilmir")

section("8. GIT VƏ LAYİHƏ FAYLLARI")
r = git("rev-parse", "--show-toplevel")
top = Path(r.stdout.strip()).resolve() if r.returncode == 0 else None
check(top == ROOT.resolve(), "bu qovluq Git repository-dir")
branch = git("branch", "--show-current")
check(branch.stdout.strip() == "main", f"cari budaq: {branch.stdout.strip() or '—'}")
status = git("status", "--porcelain")
check(status.returncode == 0 and status.stdout.strip() == "",
      "git status təmizdir (commit olunmamış dəyişiklik yoxdur)")
if status.stdout.strip():
    for line in status.stdout.splitlines()[:12]:
        print("    ", line)
head = git("log", "-1", "--format=%h %s")
check(head.returncode == 0 and bool(head.stdout.strip()), f"son commit: {head.stdout.strip() or '—'}")

tracked = git("ls-files").stdout
check(".env" not in tracked.splitlines(), ".env izlənən fayllar arasında deyil")
check("scripts/yoxlama_01.py" in tracked.splitlines(), "validator Git-də izlənir")
check("requirements.lock" in tracked.splitlines(), "requirements.lock Git-də izlənir")
check("README.md" in tracked.splitlines(), "README.md Git-də izlənir")
check("dersler/ders_01.html" in tracked.splitlines(), "Dərs 01 HTML Git-də izlənir")

readme = (ROOT / "README.md").read_text(encoding="utf-8", errors="ignore")
check("Mac-first" in readme, "README Mac-first layihəsini izah edir")
check((ROOT / "scripts/tam_yukleme_yoxlama_01.sh").is_file(),
      "tam_yukleme_yoxlama_01.sh mövcuddur")
check((ROOT / "scripts/tam_yukleme_yoxlama_01.sh").stat().st_mode & stat.S_IXUSR != 0,
      "tam_yukleme_yoxlama_01.sh icra hüququna malikdir")

print("\n" + "=" * 70)
print(f"YEKUN NƏTİCƏ: {passed} PASS, {failed} FAIL")
print("=" * 70)
if failed:
    print("Yuxarıdakı [FAIL] sətirlərini düzəldin və skripti yenidən işlədin.")
    sys.exit(1)
print("HƏR ŞEY HAZIRDIR: Dərs 01 — Mac mühiti və layihə skeleti hazırdır.")
sys.exit(0)
