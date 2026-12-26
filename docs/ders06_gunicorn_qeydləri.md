# Dərs 06 — Mac-da istehsal sınağı qeydləri

- Tarix: 26 dekabr 2026
- `wsgi.py` → `application = create_app()`; `wsgi:application` Gunicorn ünvanı.
- 19 route, 6 blueprint: auth, classes, main, students, teachers, timetable.
- `gunicorn.conf.py`: bind 127.0.0.1:8000, workers 2, worker_class sync, timeout 30.
- Gunicorn 27.0.1; Python 3.14.3; 8000 portu yalnız loopback.
- `/health` → 200 `{"db":true,"status":"ok"}`; Server: gunicorn.
- Girişsiz `/` → 302 `/login?next=/?`; `/students/`, `/timetable/` → 302.
- Login cookie: HttpOnly, SameSite=Lax. CSRF-siz POST → 400.
- Admin login → 302 `/`; q=Məmməd → Cəmi 50 nəticə; 7D cümə → 26/26/14.
- `/timetable/grid` → `id="schedule"`, tam `<html>` yoxdur.
- 40 paralel `/health` sorğusu → 40×200; 2 worker; master 1.
- Validator: `scripts/yoxlama_06.py`, nəticə: 65 PASS, 0 FAIL.
- Növbəti: Dərs 07 — VM-ə deploy (Nginx, systemd, HTTPS).
