# Dərs 08 — bərpa sınağı nəticəsi

- Tarix: 26 dekabr 2026
- Mənbə dump (VM): `/home/tariyel/backups/d07-20261226-154605/mekteb_erp.dump`
- Mac-dakı surət: `/tmp/mekteb_d08_restore.dump` (421473 bayt)
- SHA-256: `e961fff1db8758593cc09fd23a7a9cb2be742f104bfde7e8a3ce6a64a795a713`
- Arxiv: 725 TOC entries, 55 `TABLE DATA`, gzip
- Test bazası: `mekteb_d08_restore_test_<tarix>_<pid>` (müvəqqəti, Mac-da)
- Bərpa nəticəsi: **1000 şagird, 1131 cədvəl yazısı, 64 müəllim, 40 sinif**
- Test bazası silindi: `mekteb_d08_restore_test_%` sorğusu boşdur.
- Canlı `mekteb_erp` bazasına toxunulmadı.

## Monitorinq nəticəsi

- `mekteb-erp.service`: active
- nginx: active
- HTTPS `/health`: `{"db":true,"status":"ok"}`
- Disk: 30%
- Son dump: `/home/tariyel/backups/d07-20261226-154605/mekteb_erp.dump`
- Nəticə: hər şey qaydasındadır
