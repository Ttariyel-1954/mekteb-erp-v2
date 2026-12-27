# Dərs 11 — Məktəb direktoruna təqdimat

Məqsəd: sistemi məktəb direktoruna 7 dəqiqədə göstərmək — giriş, Panel,
Şagirdlər, Müəllimlər, Siniflər, Dərs cədvəli, rollar, React nümunəsi və Canlı API.

## Bir komanda

```bash
cd ~/mekteb-erp
bash scripts/d11_direktor_teqdimati.sh
```

Skriptin işi:

1. Dərs 04 (76 PASS), Dərs 09 (100 PASS), Dərs 10 (116 PASS) yoxlamalarını işlədir.
2. Flask-ı `127.0.0.1:5099` ünvanında başladır, `/health` cavabını yoxlayır.
3. Brauzerdə `/login` səhifəsini açır və 7 dəqiqəlik ssenarini çap edir.
4. Ctrl+C ilə serveri təmizləyir.

Hazırlıq yoxlaması: `bash scripts/d11_direktor_teqdimati.sh --yoxla`
Yoxlamasız başlatma: `bash scripts/d11_direktor_teqdimati.sh --tez`
Port dəyişmə: `D11_PORT=5100 ...`; brauzer açılmasın: `D11_NO_OPEN=1 ...`

## Ssenari

| Vaxt | Bölmə | Göstərilən |
|---|---|---|
| 0:00 | Giriş | `admin / DemoPass123!` |
| 0:40 | Panel | 1000 şagird, 64 müəllim, 40 sinif, 2000 valideyn, 1131 dərs |
| 1:40 | Şagirdlər | "Məmməd" → 50 nəticə, Bax, Redaktə, Deaktiv |
| 2:55 | Müəllimlər / Siniflər | Müəllim kartı, 7D kartı, "Həftəlik cədvəli aç" |
| 4:00 | Dərs cədvəli | 7D, Cümə → Plan 26 / Cədvəldə 26 / Boş 14 |
| 5:10 | Rollar | `muellim01` ilə giriş → /timetable/new → 403 |
| 5:50 | React nümunəsi | 8 səhifə, CRUD (localStorage), CSV, tema |
| 6:50 | Canlı API | `/static/demo-app/index.html#api` — real 1000, "Məmməd" 50 |
| 7:30 | Yekun | 30 saniyəlik nitq, sual-cavab, Ctrl+C |

## Vacib fərq

- **Əsas Flask tətbiqi** — real PostgreSQL bazası.
- **React nümunəsi** — demo interfeys; CRUD düymələri `localStorage`-dadır.
- **Canlı API** — React nümunəsindəki real API-dən oxuyan read-only səhifə.

## Təhlükəsizlik

- `.env`, `SECRET_KEY`, `DB_PASSWORD` təqdimatda göstərilmir.
- Real bazada dəyişiklik yalnız zərurət olsa, əvvəlcədən razılaşdırılır.
- Təqdimatdan sonra server Ctrl+C ilə dayandırılır.
