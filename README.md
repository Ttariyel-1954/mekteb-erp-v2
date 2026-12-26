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
```

## Təhlükəsizlik

- `.env` faylı Git-ə verilmir.
- `SECRET_KEY` və `DB_PASSWORD` heç kimlə paylaşılmır.
- `.venv/`, `backups/*.dump` Git-ə girmir.

Əsas Mac-first kurs tamamlandı: **Dərs 08 — Təhvil və bərpa**.
