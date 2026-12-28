# Məktəb ERP — Mac-first quruluş

Bu layihə əvvəl Linux VM-də qurulmuş Məktəb ERP layihəsinin Mac-də sıfırdan,
addım-addım qurulan versiyasıdır. Prinsip sadədir: **əvvəl Mac-da qur və yoxla,
sonra VM-ə deploy et.**

## Mövcud vəziyyət

- **Dərs 01:** Mac mühiti və layihə skeleti tamamlandı (54 PASS, 0 FAIL).
- **Dərs 02:** VM-dən bazanın Mac-a köçürülməsi tamamlandı (78 PASS, 0 FAIL; 85 yoxlama, 0 uğursuz).
- **Dərs 03:** Flask tətbiqinin əsası (I hissə) — 80 PASS, 0 FAIL.
- **Dərs 04:** Tətbiqin tamamlanması və dərs cədvəli (HTMX) — 76 PASS, 0 FAIL.
- **Dərs 05:** Git və GitHub: layihəni təhlükəsiz paylaş — validator `yoxlama_05.py`.
- **Dərs 06:** Mac-da istehsal sınağı: wsgi.py, Gunicorn, curl — validator `yoxlama_06.py`.
- **Dərs 07:** VM-ə deploy: systemd, Nginx, HTTPS — validator `yoxlama_07.py`.
- **Dərs 08:** Təhvil və bərpa: monitorinq, ehtiyat, bərpa sınağı, qəbul aktı — validator `yoxlama_08.py` (84 PASS, 0 FAIL).
- **Dərs 09:** Müasir frontend: React 19 + Vite 8 + TypeScript 7 ilə interaktiv UI nümunəsi — validator `yoxlama_09.py` (100 PASS, 0 FAIL).
- **Dərs 10:** Real API: Flask JSON endpoint-ləri, 401/403 sərhədləri və React “Canlı API” səhifəsi — validator `yoxlama_10.py` (116 PASS, 0 FAIL).
- **Dərs 11:** Direktora təqdimat: 7 dəqiqəlik ssenari və bir komanda script — `bash scripts/d11_direktor_teqdimati.sh`; validator `yoxlama_11.py` (80 PASS, 0 FAIL).

## Mühit

| Tərkib | Versiya |
|---|---|
| macOS | Apple Silicon (arm64) |
| Python | 3.14.3 (.venv) |
| PostgreSQL | 18.7 (Homebrew) |
| Flask | 3.1.3 |
| psycopg | 3.3.10 |
| Gunicorn | 27.0.1 |

## Layihə qovluqları

- `app/` — Flask tətbiqi (sonrakı dərslər)
- `baza/` — SQL mənbələri və köçürmə sənədləri
- `scripts/` — yoxlama və yükləmə skriptləri
- `deploy/` — VM üçün systemd/Nginx konfiqləri (sonra)
- `docs/` — texniki sənədlər
- `dersler/` — HTML dərslər
- `backups/` — ehtiyatlar (Git-ə girmir)

## İlk quraşdırma

```bash
cd ~/mekteb-erp
bash scripts/tam_yukleme_yoxlama_01.sh --qur
```

## Yalnız yoxlama

```bash
cd ~/mekteb-erp
bash scripts/tam_yukleme_yoxlama_01.sh --yoxla
bash scripts/tam_yukleme_yoxlama_02.sh --yoxla
bash scripts/tam_yukleme_yoxlama_03.sh --yoxla
bash scripts/tam_yukleme_yoxlama_04.sh --yoxla
bash scripts/tam_yukleme_yoxlama_05.sh --yoxla
bash scripts/tam_yukleme_yoxlama_06.sh --yoxla
bash scripts/tam_yukleme_yoxlama_07.sh --yoxla
bash scripts/tam_yukleme_yoxlama_08.sh --yoxla
bash scripts/tam_yukleme_yoxlama_09.sh --yoxla
bash scripts/tam_yukleme_yoxlama_10.sh --yoxla
bash scripts/tam_yukleme_yoxlama_11.sh
```


## Təqdimat interfeysi (frontend)

- Bütün səhifələr vahid dizayn sistemindən istifadə edir: tünd sidebar, açıq sahə, status kartları, yumşaq kölgələr.
- Giriş ekranı: `/login` — iki hissəli brendli təqdimat + forma.
- Layihə təqdimatı: `/static/teqdimat.html` — hero, rəqəmlər, imkanlar, arxitektura və “təhvilə hazır” bölməsi.
- Dizayn sistemi: `app/static/app.css`, davranış: `app/static/app.js`.
- Təqdimat səhifəsinin ayrıca stili: `app/static/teqdimat.css`.


### Ekran görüntüləri

- [Panel](docs/screenshots/dashboard.png) · [Giriş](docs/screenshots/login.png) · [Dərs cədvəli](docs/screenshots/timetable.png) · [Təqdimat səhifəsi](docs/screenshots/teqdimat.png)
- React nümunəsi: [Panel](docs/screenshots/demo_dashboard.png) · [Şagirdlər](docs/screenshots/demo_students.png) · [Cədvəl](docs/screenshots/demo_timetable.png) · [Qaranlıq tema](docs/screenshots/demo_dark.png) · [Canlı API](docs/screenshots/demo_api.png)

## Təhlükəsizlik

- `.env` faylı Git-ə verilmir.
- `SECRET_KEY` və `DB_PASSWORD` heç kimlə paylaşılmır.
- `.venv/`, `backups/*.dump` Git-ə girmir.

Əsas Mac-first kurs tamamlandı: **Dərs 08 — Təhvil və bərpa**. Əlavə: **Dərs 09 — Müasir frontend (React)**.

Frontend nümunəsi: `/static/demo-app/index.html` (login tələb etmir). Canlı API: `/static/demo-app/index.html#api` (giriş tələb edir).
Mənbə: `frontend_demo/`.

## ERP seçimi üçün AI brifi

- [İzahlı təlimat](docs/erp_ai_brief.md)
- [Birbaşa AI-yə veriləcək prompt](docs/erp_ai_brief_prompt.txt)
- [AI cavablarını müqayisə edən jüri promptu](docs/erp_ai_brief_compare.txt)
