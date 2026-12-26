# Dərs 08 — Təhvil-qəbul aktı (şablon)

Bu akt Dərs 08-dəki yoxlamaların nəticəsini təsdiqləmək üçün doldurulur.
Blank xanaları təhvil verən və qəbul edən birlikdə doldurur.

| Sahə | Dəyər |
|---|---|
| Təhvil verən | ______________________ |
| Qəbul edən | ______________________ |
| Tarix | ______________________ |
| Layihə | Məktəb ERP |
| Repo | `github.com/Ttariyel-1954/mekteb-erp-v2` |
| Commit (`git rev-parse HEAD`) | ______________________ |
| VM / IP | linux-lab / 192.168.252.7 |
| Xidmət | `mekteb-erp.service` (Gunicorn, 2 worker) |
| Veb server | Nginx 80 → 301, 443 → 127.0.0.1:8000 |
| Baza | PostgreSQL `mekteb_erp` |

## Yoxlama siyahısı

- [ ] Dərs 01–07 validatorları 0 FAIL verir.
- [ ] `bash scripts/d08_saglamliq.sh` → "NƏTİCƏ: hər şey qaydasındadır".
- [ ] `bash scripts/d08_restore_test.sh DUMP` → `1000|1131|64|40`.
- [ ] Test bazası qalmayıb: `mekteb_d08_restore_test_%` sorğusu boşdur.
- [ ] `d07_dump.sh` ilə dump yaradılıb, `pg_restore --list` 725 TOC göstərir.
- [ ] Sənədlər: Dərs 07 deploy qeydləri, Dərs 08 qəbul aktı, istifadəçi bələdçisi.
- [ ] Admin təlimi: login, axtarış, 7D cədvəli, müəllim hüquqları, çıxış.
- [ ] `.env` buraxdır, `chmod 600`; `SECRET_KEY`, DB parolu paylaşılmayıb.
- [ ] Ehtiyat ən azı iki yerdə (VM və Mac) saxlanılır.
- [ ] Təcili hal runbook-u qəbul edənə izah olunub.

## Nəticə

- [ ] Qəbul edildi
- [ ] Şərtlərlə qəbul edildi: ______________________________________
- [ ] Rədd edildi: _______________________________________________

## İmzalar

Təhvil verən: __________________ imza: ______________  Tarix: __________

Qəbul edən: ____________________ imza: ______________  Tarix: __________

> Bu sənəd şablondur. Hər doldurulan akt ayrıca kopyada saxlanılır və
> repo-dakı şablon dəyişdirilmir.
