#!/usr/bin/env python3
"""Dərs 04 — Tətbiqin tamamlanması və dərs cədvəli modulu üçün yoxlama.

İstifadə:
    cd ~/mekteb-erp
    .venv/bin/python scripts/yoxlama_04.py

Validator müvəqqəti bir dərs əlavə edib onu silir; sonda cədvəl sayı yenidən 1131 olur.
Heç bir daimi məlumat dəyişmir.
"""

from pathlib import Path
import os
import re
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


def pills(html_text):
    return dict(re.findall(
        r'<div class="summary-pill"><span>([^<]+)</span><b>(\d+)</b>', html_text))


print("=" * 72)
print("MƏKTƏB ERP — DƏRS 04 YOXLAMASI (tam tətbiq + dərs cədvəli)")
print("=" * 72)

section("1. FAYLLAR, SİNTAKSİS VƏ ROUTE-LAR")
FILES = [
    "app/__init__.py", "app/db.py", "app/decorators.py", "app/auth.py",
    "app/main.py", "app/students.py", "app/teachers.py", "app/classes.py",
    "app/timetable.py",
    "app/templates/base.html", "app/templates/login.html",
    "app/templates/dashboard.html",
    "app/templates/students/list.html", "app/templates/students/detail.html",
    "app/templates/students/form.html",
    "app/templates/teachers/list.html", "app/templates/teachers/detail.html",
    "app/templates/classes/list.html", "app/templates/classes/detail.html",
    "app/templates/timetable/list.html", "app/templates/timetable/_grid.html",
    "app/templates/timetable/form.html",
    "app/templates/errors/400.html", "app/templates/errors/403.html",
    "app/templates/errors/404.html", "app/templates/errors/500.html",
    "app/static/app.css", "app/static/vendor/bootstrap.min.css",
    "app/static/vendor/bootstrap.bundle.min.js", "app/static/vendor/htmx.min.js",
]
missing = [name for name in FILES if not (ROOT / name).is_file()]
check(not missing, f"{len(FILES)} əsas fayl yerindədir")
for name in missing:
    print("    - yoxdur:", name)

import py_compile
try:
    for pyfile in sorted((ROOT / "app").glob("*.py")):
        py_compile.compile(str(pyfile), doraise=True)
    check(True, f"{len(list((ROOT / 'app').glob('*.py')))} app modulu kompilyasiya olunur")
except Exception as exc:
    check(False, f"py_compile xətası: {exc}")

try:
    from app import create_app
    from app import db
    app = create_app({"TESTING": True})
    check(True, "create_app() uğurla işlədi")
except Exception as exc:
    check(False, f"create_app() xətası: {exc}")
    print("\n" + "=" * 72)
    print(f"YEKUN NƏTİCƏ: {passed} PASS, {failed} FAIL")
    print("=" * 72)
    sys.exit(1)

rules = list(app.url_map.iter_rules())
endpoints = {r.endpoint for r in rules}
core_rules = [r for r in rules if not r.rule.startswith("/api/")]
api_rules = [r for r in rules if r.rule.startswith("/api/")]
check(len(core_rules) == 19 and len(api_rules) == 3,
      f"19 əsas route + 3 API route (faktiki {len(rules)})")
for ep in [
    "students.student_detail", "students.student_new", "students.student_edit",
    "students.student_deactivate", "teachers.list_teachers", "teachers.teacher_detail",
    "classes.list_classes", "classes.class_detail", "timetable.index",
    "timetable.grid", "timetable.entry_new", "timetable.entry_edit",
    "timetable.entry_delete",
]:
    check(ep in endpoints, f"endpoint mövcuddur: {ep}")

section("2. YENİ SƏHİFƏLƏR (ADMİN)")
with app.test_client() as client:
    r = client.get("/login")
    t = token_from(r.get_data(as_text=True))
    r = client.post("/login", data={"username": "admin", "password": "DemoPass123!",
                                     "csrf_token": t})
    check(r.status_code == 302, "admin ilə login -> 302")
    token = token_from(client.get("/students/new").get_data(as_text=True))

    for path in ["/students/", "/students/1", "/students/new", "/students/1/edit",
                 "/teachers/", "/teachers/1", "/classes/", "/classes/16",
                 "/timetable/", "/timetable/new", "/timetable/490/edit"]:
        r = client.get(path)
        check(r.status_code == 200, f"admin {path} -> 200")

    r = client.get("/students/")
    body = r.get_data(as_text=True)
    check("Yeni şagird" in body and "Bax" in body,
          "şagird siyahısında ‘Yeni şagird’ və ‘Bax’ linkləri var")
    check("Cəmi 1000 nəticə" in body, "şagird siyahısı 1000 nəticə göstərir")
    r = client.get("/")
    body = r.get_data(as_text=True)
    check('href="/teachers/"' in body and 'href="/classes/"' in body
          and 'href="/timetable/"' in body,
          "dashboard/navbar yeni modullara link verir")
    r = client.get("/teachers/")
    check("Müəllimlər" in r.get_data(as_text=True), "müəllimlər səhifəsi açılır")
    r = client.get("/classes/")
    body = r.get_data(as_text=True)
    check("7D" in body and "40" in body, "siniflər səhifəsində 7D və sinif sayı var")
    r = client.get("/students/1")
    check("SV00000001" in r.get_data(as_text=True), "şagird detalı gəlir")

    # Səhv forma: məcburi sahələr boşdursa yeni şagird YARADILMAMALIDIR.
    before = client.get("/students/").get_data(as_text=True).count("Cəmi 1000 nəticə")
    r = client.post("/students/new", data={"csrf_token": token})
    check(r.status_code == 200 and "Ad boş ola bilməz." in r.get_data(as_text=True),
          "boş şagird forması 200 və doğrulama mesajı verir")
    r = client.get("/students/")
    check("Cəmi 1000 nəticə" in r.get_data(as_text=True),
          "uğursuz forma şagird sayını dəyişmir")

    r = client.get("/students/999999")
    check(r.status_code == 404, "olmayan şagird detalı -> 404")

section("3. DƏRS CƏDVƏLİ: FİLTR VƏ HTMX")
with app.test_client() as client:
    client.get("/login")
    t = token_from(client.get("/login").get_data(as_text=True))
    client.post("/login", data={"username": "admin", "password": "DemoPass123!",
                                 "csrf_token": t})
    r = client.get("/timetable/", query_string={"view": "class", "class_id": "16", "day": "5"})
    html = r.get_data(as_text=True)
    p = pills(html)
    check(r.status_code == 200, "7D cümə cədvəli -> 200")
    check(p.get("Plan") == "26" and p.get("Cədvəldə") == "26" and p.get("Boş") == "14",
          f"7D göstəriciləri: Plan 26 / Cədvəldə 26 / Boş 14 (faktiki {p})")
    check('hx-get="/timetable/grid"' in html and 'hx-target="#schedule"' in html,
          "filtr formasında HTMX hx-get və hx-target var")
    check('hx-trigger="change, submit"' in html and 'hx-indicator="#grid-indicator"' in html,
          "HTMX hx-trigger və indikatoru var")
    check('hx-sync="this:replace"' in html, "HTMX hx-sync var")
    r = client.get("/timetable/grid", query_string={"view": "class", "class_id": "16", "day": "5"})
    g = r.get_data(as_text=True)
    check(r.status_code == 200 and 'id="schedule"' in g, "/timetable/grid qismi qaytarır")
    check("<html" not in g.lower() and "<body" not in g.lower(),
          "grid cavabı tam HTML deyil — yalnız #schedule qismidir")
    r = client.get("/timetable/", query_string={"view": "teacher", "teacher_id": "42"})
    check(r.status_code == 200 and "—" in r.get_data(as_text=True),
          "müəllim görünüşü açılır")
    r = client.get("/timetable/", query_string={"view": "yanlis"})
    check(r.status_code == 200, "naməlum view təhlükəsiz sinif görünüşünə düşür")
    r = client.get("/timetable/new", query_string={"class_id": "16", "day": "5", "period": "8"})
    check(r.status_code == 200, "boş xanadan yeni dərs forması açılır")
    r = client.get([ru for ru in app.url_map.iter_rules() if ru.endpoint == "timetable.index"][0].rule + "?view=class&class_id=16&day=5")
    check("7D" in r.get_data(as_text=True), "7D filtrində cədvəl 7D-ni göstərir")

section("4. DƏRS CƏDVƏLİ: ƏLAVƏ → REDAKTƏ → KONFLİKT → SİLMƏ")

def scalar(sql, params=()):
    with app.app_context():
        row = db.query(sql, params, one=True)
        return row

base_count = scalar("SELECT count(*) AS n FROM mekteb.timetable_entries")["n"]
check(base_count == 1131, f"başlanğıcda cədvəl sayı 1131-dir (faktiki {base_count})")
slot = scalar("""
    SELECT count(*) AS n FROM mekteb.timetable_entries
    WHERE class_id=16 AND day_of_week=5 AND period_no=8
""")["n"]
check(slot == 0, "test xanası (7D, cümə 8) başlanğıcda boşdur")

created_id = None
try:
    with app.test_client() as client:
        r = client.get("/login")
        t = token_from(r.get_data(as_text=True))
        client.post("/login", data={"username": "admin", "password": "DemoPass123!",
                                     "csrf_token": t})
        token = token_from(client.get("/timetable/new").get_data(as_text=True))

        r = client.post("/timetable/new", data={
            "class_subject_id": "197", "day_of_week": "5", "period_no": "8",
            "room_id": "16", "csrf_token": token,
        })
        check(r.status_code == 302 and "class_id=16" in r.headers.get("Location", ""),
              "yeni dərs əlavə olundu -> 302")
        row = scalar("""
            SELECT id, class_id, class_subject_id, teacher_id, room_id, day_of_week, period_no
            FROM mekteb.timetable_entries
            WHERE class_id=16 AND day_of_week=5 AND period_no=8
        """)
        if row:
            created_id = row["id"]
            check(row["class_subject_id"] == 197 and row["teacher_id"] == 42,
                  "əlavə olunan dərs 7D · Musiqi · müəllim 42-dir")
            check(row["room_id"] == 16, "otaq 16-dır")
        check(scalar("SELECT count(*) AS n FROM mekteb.timetable_entries")["n"] == 1132,
              "əlavədən sonra cədvəl sayı 1132-dir")

        r = client.get("/timetable/", query_string={"view": "class", "class_id": "16", "day": "5"})
        p = pills(r.get_data(as_text=True))
        check(p.get("Cədvəldə") == "27" and p.get("Boş") == "13" and p.get("Plan") == "26",
              "7D göstəriciləri 26 plan / 27 cədvəl / 13 boş olur")

        if created_id is not None:
            # Konflikt: 7D-in Çərşənbə axşamı 6-cı saatı artıq Musiqi ilə doludur.
            r = client.post("/timetable/new", data={
                "class_subject_id": "197", "day_of_week": "2", "period_no": "6",
                "room_id": "16", "csrf_token": token,
            })
            check(r.status_code == 200 and "artıq dərs var" in r.get_data(as_text=True),
                  "konflikt trigger-i 23505 qaytarır və mesaj göstərilir")
            check(scalar("SELECT count(*) AS n FROM mekteb.timetable_entries")["n"] == 1132,
                  "konflikt zamanı yeni sətir yazılmır")

            # Redaktə: Cümə 8-dən Bazar ertəsi 3-ə
            r = client.get(f"/timetable/{created_id}/edit")
            check(r.status_code == 200, "dərsin redaktə formu 200")
            token2 = token_from(r.get_data(as_text=True)) or token
            r = client.post(f"/timetable/{created_id}/edit", data={
                "class_subject_id": "197", "day_of_week": "1", "period_no": "3",
                "room_id": "16", "csrf_token": token2,
            })
            check(r.status_code == 302, "dərs redaktə olundu -> 302")
            row2 = scalar("SELECT day_of_week, period_no FROM mekteb.timetable_entries WHERE id=%s",
                          (created_id,))
            check(row2 and row2["day_of_week"] == 1 and row2["period_no"] == 3,
                  "redaktədən sonra dərs bazar ertəsi 3-cü saatdadır")
            check(scalar("SELECT count(*) AS n FROM mekteb.timetable_entries")["n"] == 1132,
                  "redaktə yeni sətir yaratmır — say 1132-dir")

            r = client.post(f"/timetable/{created_id}/delete", data={"csrf_token": token2})
            check(r.status_code == 302, "dərs silindi -> 302")
            check(scalar("SELECT count(*) AS n FROM mekteb.timetable_entries WHERE id=%s",
                         (created_id,))["n"] == 0, "silinən dərs bazada yoxdur")
            created_id = None
            check(scalar("SELECT count(*) AS n FROM mekteb.timetable_entries")["n"] == 1131,
                  "silmədən sonra cədvəl yenə 1131 sətirdir")
finally:
    if created_id is not None:
        scalar("DELETE FROM mekteb.timetable_entries WHERE id=%s", (created_id,))

section("5. ROL İCAZƏLƏRİ")
with app.test_client() as c:
    r = c.get("/timetable/", follow_redirects=False)
    check(r.status_code == 302 and "/login" in r.headers.get("Location", ""),
          "girişsiz /timetable/ -> login 302")
with app.test_client() as teacher:
    r = teacher.get("/login")
    t = token_from(r.get_data(as_text=True))
    r = teacher.post("/login", data={"username": "muellim01", "password": "DemoPass123!",
                                      "csrf_token": t})
    check(r.status_code == 302, "muellim01 login oldu")
    r = teacher.get("/timetable/")
    html = r.get_data(as_text=True)
    check(r.status_code == 200 and "Dərs cədvəli" in html,
          "müəllim timetable.view ilə cədvəli görür")
    check("+ Yeni dərs" not in html, "müəllim ‘Yeni dərs’ düyməsini görmür")
    check(teacher.get("/timetable/new").status_code == 403,
          "müəllim timetable.edit olmadan /timetable/new -> 403")
    check(teacher.get("/students/new").status_code == 403,
          "müəllim students.edit olmadan /students/new -> 403")
    check(teacher.get("/students/1/edit").status_code == 403,
          "müəllim students.edit olmadan şagird redaktəsinə -> 403")
    check(teacher.get("/teachers/").status_code == 200, "müəllim müəllimlər siyahısına baxa bilir")

section("6. YEKUN VƏZİYYƏT")
check(scalar("SELECT count(*) AS n FROM mekteb.timetable_entries")["n"] == 1131,
      "yekun cədvəl sayı 1131-dir")
check(scalar("SELECT count(*) AS n FROM mekteb.students")["n"] == 1000,
      "şagird sayı 1000-dir (test məlumatı qalmayıb)")
check(scalar("SELECT count(*) AS n FROM mekteb.timetable_entries WHERE day_of_week=5 AND period_no=8 AND class_id=16")["n"] == 0,
      "test xanası yenidən boşdur")

print("\n" + "=" * 72)
print(f"YEKUN NƏTİCƏ: {passed} PASS, {failed} FAIL")
print("=" * 72)
if failed:
    print("Yuxarıdakı [FAIL] sətirlərini düzəldin və skripti yenidən işlədin.")
    sys.exit(1)
print("HƏR ŞEY HAZIRDIR: Dərs 04 tətbiqi və dərs cədvəli işləyir.")
sys.exit(0)
