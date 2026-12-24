#!/usr/bin/env python3
"""Dərs 02 — VM-dən gələn bazanın Mac-da bərpasını yoxlayır.

İstifadə:
    cd ~/mekteb-erp
    .venv/bin/python scripts/yoxlama_02.py

Validator .env-dəki mekteb_app bağlantısından istifadə edir; heç bir data dəyişmir.
"""

from pathlib import Path
import hashlib
import os
import platform
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))

from dotenv import dotenv_values
import psycopg
from psycopg.rows import dict_row

passed = 0
failed = 0
env = dotenv_values(ROOT / ".env")
DUMP = ROOT / "backups/vm/mekteb_erp.dump"
SHA = Path(str(DUMP) + ".sha256")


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


def run(cmd, timeout=60):
    try:
        return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True,
                              timeout=timeout)
    except FileNotFoundError:
        return subprocess.CompletedProcess(cmd, 127, "", "command not found")
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(cmd, 124, "", "timeout")


def scalar(sql, params=None):
    with conn.cursor() as cur:
        cur.execute(sql, params)
        row = cur.fetchone()
        return row[0] if row else None


def one(sql, params=None):
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(sql, params)
        return cur.fetchone()


print("=" * 72)
print("MƏKTƏB ERP — DƏRS 02 YOXLAMASI (VM-dən Mac-a baza köçürülməsi)")
print("=" * 72)

section("1. DUMP FAYLI VƏ MANİFEST")
check(platform.system() == "Darwin", f"macOS: {platform.mac_ver()[0]}")
exists = DUMP.is_file()
check(exists, f"VM dump-u var: backups/vm/mekteb_erp.dump ({DUMP.stat().st_size if exists else 0} bayt)")
if exists:
    check(DUMP.stat().st_size > 100_000, "dump 100 KB-dan böyükdür")
    check(DUMP.read_bytes()[:1] == b"P", "dump custom pg_dump formatındadır (PGDMP başlığı)")
sha_text = SHA.read_text().strip() if SHA.is_file() else ""
check(SHA.is_file(), "SHA-256 manifesti var: backups/vm/mekteb_erp.dump.sha256")
m = re.search(r"^([0-9a-f]{64})[ \t]+\*?(.+?)$", sha_text, re.M)
if exists and SHA.is_file():
    actual = hashlib.sha256(DUMP.read_bytes()).hexdigest()
    expected = m.group(1) if m else ""
    check(expected == actual, f"SHA-256 dump-a uyğundur: {actual[:16]}…")
else:
    check(False, "SHA-256 yoxlanmadı — dump və ya manifest yoxdur")

list_r = run(["pg_restore", "--list", str(DUMP)])
toc = list_r.stdout if list_r.returncode == 0 else ""
check(list_r.returncode == 0 and len(toc.splitlines()) > 50,
      f"pg_restore --list dump-u oxuyur ({len(toc.splitlines())} sətir)")
for needle, label, expected in [
    (" TABLE mekteb ", "cədvəl", 55),
    (" VIEW mekteb ", "view", 15),
    (" FUNCTION mekteb ", "funksiya", 12),
    (" TRIGGER mekteb ", "trigger", 7),
    (" INDEX ", "indeks", 28),
]:
    n = toc.count(needle)
    check(n == expected, f"dump TOC: {n} {label} (gözlənilən {expected})")
dbline = next((line for line in toc.splitlines()[:20] if "dbname:" in line), "")
check("mekteb_erp" in dbline, f"dump mekteb_erp bazasından alınıb: {dbline.strip()}")

create_r = run(["pg_restore", "--create", "-f", "-", str(DUMP)])
create_txt = create_r.stdout if create_r.returncode == 0 else ""
create_ok = ("CREATE DATABASE mekteb_erp WITH TEMPLATE = template0 ENCODING = 'UTF8' "
             "LOCALE_PROVIDER = icu LOCALE = 'C.UTF-8' ICU_LOCALE = 'az-Latn-AZ';" in create_txt)
check(create_ok, "dump CREATE DATABASE əmrində encoding, locale və ICU atributları var")
check("ALTER DATABASE mekteb_erp OWNER TO mekteb_owner;" in create_txt,
      "dump baza sahibini mekteb_owner kimi saxlayır")

section("2. MEKTEB_APP BAĞLANTISI VƏ BAZA ATRIBUTLARI")
conn = None
try:
    conn = psycopg.connect(
        host=env.get("DB_HOST", "127.0.0.1"), port=env.get("DB_PORT", "5432"),
        dbname=env.get("DB_NAME", "mekteb_erp"), user=env.get("DB_USER", "mekteb_app"),
        password=env.get("DB_PASSWORD", ""), connect_timeout=5,
    )
    conn.autocommit = True
    check(True, "mekteb_app rolu ilə mekteb_erp bazasına qoşulma uğurludur")
except Exception as exc:
    check(False, f"mekteb_app bağlantısı uğursuz: {exc}")

if conn is None:
    print("\n" + "=" * 72)
    print(f"YEKUN NƏTİCƏ: {passed} PASS, {failed} FAIL")
    print("Baza bağlantısı olmadığı üçün qalan yoxlamalar işlənmədi.")
    print("=" * 72)
    sys.exit(1)

who = one("SELECT current_user AS u, current_database() AS d, current_setting('server_version') AS v")
check(who["u"] == "mekteb_app", f"cari PostgreSQL istifadəçisi: {who['u']}")
check(who["d"] == "mekteb_erp", f"cari baza: {who['d']}")
check(who["v"].split()[0].startswith("18."), f"PostgreSQL server: {who['v']}")

attrs = one("""
    SELECT pg_get_userbyid(datdba) AS owner, pg_encoding_to_char(encoding) AS enc,
           datcollate, datctype, datlocprovider, datlocale
    FROM pg_database WHERE datname = current_database()
""")
check(attrs["owner"] == "mekteb_owner", f"baza sahibi: {attrs['owner']}")
check(attrs["enc"] == "UTF8", f"encoding: {attrs['enc']}")
check(attrs["datcollate"] == "C.UTF-8", f"datcollate: {attrs['datcollate']}")
check(attrs["datctype"] == "C.UTF-8", f"datctype: {attrs['datctype']}")
check(attrs["datlocprovider"] == "i", f"locale provider: {attrs['datlocprovider']} (ICU)")
check(attrs["datlocale"] == "az-Latn-AZ", f"ICU locale: {attrs['datlocale']}")

schema_owner = scalar("""
    SELECT pg_get_userbyid(nspowner) FROM pg_namespace WHERE nspname='mekteb'
""")
check(schema_owner == "mekteb_owner", f"mekteb sxeminin sahibi: {schema_owner}")

section("3. ROLLARIN ATRIBUTLARI")
with conn.cursor(row_factory=dict_row) as cur:
    cur.execute("""
        SELECT rolname, rolcanlogin, rolsuper, rolcreatedb, rolcreaterole, rolinherit, rolconnlimit
        FROM pg_roles
        WHERE rolname IN ('mekteb_owner', 'mekteb_app', 'mekteb_ro')
        ORDER BY rolname
    """)
    roles = {r["rolname"]: r for r in cur.fetchall()}
check(len(roles) == 3, "üç mekteb rolu mövcuddur")
if len(roles) == 3:
    check(roles["mekteb_owner"]["rolcanlogin"] is False, "mekteb_owner NOLOGIN-dir")
    check(roles["mekteb_app"]["rolcanlogin"] is True, "mekteb_app LOGIN-dir")
    check(roles["mekteb_ro"]["rolcanlogin"] is True, "mekteb_ro LOGIN-dir")
    check(not any(r["rolsuper"] for r in roles.values()), "heç bir mekteb rolu superuser deyil")
    check(not any(r["rolcreatedb"] for r in roles.values()), "heç bir mekteb rolu CREATEDB deyil")
    check(not any(r["rolcreaterole"] for r in roles.values()), "heç bir mekteb rolu CREATEROLE deyil")
    check(all(r["rolconnlimit"] == -1 for r in roles.values()), "rol bağlantı limiti limitsizdir (-1)")

section("4. OBYEKTLƏRİN SAYI VƏ SAHİBLİYİ")
obj = one("""
    SELECT
      (SELECT count(*)::bigint FROM information_schema.tables
         WHERE table_schema='mekteb' AND table_type='BASE TABLE') AS tables,
      (SELECT count(*)::bigint FROM information_schema.views
         WHERE table_schema='mekteb') AS views,
      (SELECT count(*)::bigint FROM information_schema.routines
         WHERE routine_schema='mekteb' AND routine_type='FUNCTION') AS functions,
      (SELECT count(*)::bigint FROM pg_trigger t
         JOIN pg_class c ON c.oid=t.tgrelid
         JOIN pg_namespace n ON n.oid=c.relnamespace
         WHERE NOT t.tgisinternal AND n.nspname='mekteb' AND t.tgname LIKE 'trg_%') AS triggers,
      (SELECT count(*)::bigint FROM pg_indexes
         WHERE schemaname='mekteb' AND indexname LIKE 'idx_%') AS indexes
""")
for key, expected in [("tables", 55), ("views", 15), ("functions", 12),
                      ("triggers", 7), ("indexes", 28)]:
    check(obj[key] == expected, f"{key}: {obj[key]} (gözlənilən {expected})")

owners = one("""
    SELECT
      count(*) FILTER (WHERE pg_get_userbyid(c.relowner) <> 'mekteb_owner') AS wrong_class,
      count(*) AS all_class
    FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
    WHERE n.nspname='mekteb' AND c.relkind IN ('r','p','v','S','m')
""")
check(owners["wrong_class"] == 0,
      f"124 cədvəl/view/sequence obyektinin hamısı mekteb_owner-a aiddir")
check(owners["all_class"] == 124, f"obyekt sayı: {owners['all_class']}")

wrong_fn = scalar("""
    SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
    WHERE n.nspname='mekteb' AND pg_get_userbyid(p.proowner) <> 'mekteb_owner'
""")
check(wrong_fn == 0, "12 funksiyanın hamısı mekteb_owner-a aiddir")
check(scalar("SELECT count(*) FROM pg_extension WHERE extname='pgcrypto'") == 1,
      "pgcrypto genişlənməsi quraşdırılıb")
check(scalar("SELECT extversion FROM pg_extension WHERE extname='pgcrypto'") == "1.4",
      "pgcrypto versiyası 1.4-dür")
check(scalar("""
    SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
    WHERE n.nspname='mekteb' AND c.relkind='S'
""") == 54, "54 sequence bərpa olunub")

dacl = scalar("""
    SELECT count(*) FROM pg_default_acl d JOIN pg_namespace n ON n.oid=d.defaclnamespace
    WHERE n.nspname='mekteb'
""")
check(dacl == 3, f"default ACL qaydası: {dacl} (gözlənilən 3)")

check(scalar("""
    SELECT count(*) FROM pg_index i JOIN pg_class c ON c.oid=i.indexrelid
    JOIN pg_namespace n ON n.oid=c.relnamespace
    WHERE n.nspname='mekteb' AND NOT i.indisvalid
""") == 0, "bütün indekslər etibarlıdır")

cons = dict((r[0], r[1]) for r in (conn.execute(
    "SELECT contype, count(*)::bigint FROM pg_constraint c JOIN pg_namespace n "
    "ON n.oid=c.connamespace WHERE n.nspname='mekteb' GROUP BY 1").fetchall()))
check(cons.get("p") == 55, f"primary key: {cons.get('p')} (gözlənilən 55)")
check(cons.get("f") == 92, f"foreign key: {cons.get('f')} (gözlənilən 92)")
check(cons.get("u") == 42, f"unique: {cons.get('u')} (gözlənilən 42)")
check(cons.get("c") == 61, f"check: {cons.get('c')} (gözlənilən 61)")

section("5. SƏTİR SAYLARI VƏ KONFLİKTSİZLİK")
counts = one("""
    SELECT
      (SELECT count(*)::bigint FROM mekteb.classes) AS classes,
      (SELECT count(*)::bigint FROM mekteb.students) AS students,
      (SELECT count(*)::bigint FROM mekteb.students WHERE status='active') AS active_students,
      (SELECT count(*)::bigint FROM mekteb.teachers) AS teachers,
      (SELECT count(*)::bigint FROM mekteb.guardians) AS guardians,
      (SELECT count(*)::bigint FROM mekteb.class_subjects) AS class_subjects,
      (SELECT count(*)::bigint FROM mekteb.timetable_entries) AS timetable,
      (SELECT count(*)::bigint FROM mekteb.rooms) AS rooms,
      (SELECT count(*)::bigint FROM mekteb.subjects) AS subjects,
      (SELECT count(*)::bigint FROM mekteb.departments) AS departments,
      (SELECT count(*)::bigint FROM mekteb.users) AS users,
      (SELECT count(*)::bigint FROM mekteb.roles) AS roles,
      (SELECT count(*)::bigint FROM mekteb.permissions) AS permissions,
      (SELECT count(*)::bigint FROM mekteb.academic_years WHERE is_active) AS active_year,
      (SELECT count(*)::bigint FROM
         (SELECT class_id, day_of_week, period_no FROM mekteb.timetable_entries
          GROUP BY 1,2,3 HAVING count(*) > 1) x) AS class_conflicts,
      (SELECT count(*)::bigint FROM
         (SELECT teacher_id, day_of_week, period_no FROM mekteb.timetable_entries
          GROUP BY 1,2,3 HAVING count(*) > 1) x) AS teacher_conflicts,
      (SELECT count(*)::bigint FROM
         (SELECT room_id, day_of_week, period_no FROM mekteb.timetable_entries
          GROUP BY 1,2,3 HAVING count(*) > 1) x) AS room_conflicts
""")
expected_counts = {
    "classes": 40, "students": 1000, "active_students": 1000, "teachers": 64,
    "guardians": 2000, "class_subjects": 516, "timetable": 1131, "rooms": 48,
    "subjects": 20, "departments": 8, "users": 70, "roles": 8,
    "permissions": 15, "active_year": 1,
}
for key, expected in expected_counts.items():
    check(counts[key] == expected, f"{key}: {counts[key]} (gözlənilən {expected})")
for key in ["class_conflicts", "teacher_conflicts", "room_conflicts"]:
    check(counts[key] == 0, f"{key}: {counts[key]}")

section("6. İCAZƏLƏR (mekteb_app və mekteb_ro)")
check(scalar("SELECT has_database_privilege('mekteb_app', current_database(), 'CONNECT')"),
      "mekteb_app bazaya CONNECT edə bilir")
check(scalar("SELECT has_database_privilege('mekteb_ro', current_database(), 'CONNECT')"),
      "mekteb_ro bazaya CONNECT edə bilir")
check(scalar("SELECT has_schema_privilege('mekteb_app', 'mekteb', 'USAGE')"),
      "mekteb_app sxemaya USAGE edə bilir")
check(scalar("SELECT has_schema_privilege('mekteb_ro', 'mekteb', 'USAGE')"),
      "mekteb_ro sxemaya USAGE edə bilir")

perm = one("""
    SELECT
      count(*) FILTER (WHERE NOT (
          has_table_privilege('mekteb_app', c.oid, 'SELECT')
          AND has_table_privilege('mekteb_app', c.oid, 'INSERT')
          AND has_table_privilege('mekteb_app', c.oid, 'UPDATE')
          AND has_table_privilege('mekteb_app', c.oid, 'DELETE'))) AS app_missing,
      count(*) FILTER (WHERE NOT has_table_privilege('mekteb_ro', c.oid, 'SELECT')) AS ro_no_select,
      count(*) FILTER (WHERE has_table_privilege('mekteb_ro', c.oid, 'INSERT')
                        OR has_table_privilege('mekteb_ro', c.oid, 'UPDATE')
                        OR has_table_privilege('mekteb_ro', c.oid, 'DELETE')) AS ro_extra
    FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
    WHERE n.nspname='mekteb' AND c.relkind='r'
""")
check(perm["app_missing"] == 0, "mekteb_app 55 cədvəlin hamısında SELECT/INSERT/UPDATE/DELETE edə bilir")
check(perm["ro_no_select"] == 0, "mekteb_ro 55 cədvəlin hamısını oxuya bilir")
check(perm["ro_extra"] == 0, "mekteb_ro heç bir cədvəldə INSERT/UPDATE/DELETE edə bilmir")
check(scalar("SELECT has_table_privilege('mekteb_ro', 'mekteb.students', 'INSERT')") is False,
      "mekteb_ro.nun students cədvəlinə INSERT hüququ yoxdur")

fn_priv = scalar("""
    SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
    WHERE n.nspname='mekteb' AND NOT (
        has_function_privilege('mekteb_app', p.oid, 'EXECUTE')
        AND has_function_privilege('mekteb_ro', p.oid, 'EXECUTE'))
""")
check(fn_priv == 0, "hər iki rol bütün funksiyaları icra edə bilir")

seq_priv = scalar("""
    SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
    WHERE n.nspname='mekteb' AND c.relkind='S' AND NOT (
        has_sequence_privilege('mekteb_app', c.oid, 'USAGE')
        AND has_sequence_privilege('mekteb_app', c.oid, 'SELECT'))
""")
check(seq_priv == 0, "mekteb_app bütün sequence-lərdə USAGE və SELECT hüququna malikdir")

print("\n" + "=" * 72)
print(f"YEKUN NƏTİCƏ: {passed} PASS, {failed} FAIL")
print("=" * 72)
if failed:
    print("Yuxarıdakı [FAIL] sətirlərini düzəldin və skripti yenidən işlədin.")
    sys.exit(1)
print("HƏR ŞEY HAZIRDIR: VM-dən gələn baza Mac-da tam bərpa olunub.")
sys.exit(0)
