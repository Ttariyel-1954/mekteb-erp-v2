# Dərs 02 — VM → Mac baza köçürmə qeydləri

Tarix: **24 dekabr 2026**

## Mənbə

- VM: **Teze-VM** (içəridə hostname **linux-lab**), istifadəçi **tariyel**
- PostgreSQL: **18.7 (Ubuntu 18.7-0ubuntu0.26.04.1)**
- Baza: **mekteb_erp**, sahibi **mekteb_owner**
- Encoding UTF8, collation C.UTF-8, ICU locale **az-Latn-AZ**
- Dump: `/tmp/mekteb_erp_vm.dump` (VM) → `backups/vm/mekteb_erp.dump` (Mac)
- Dump formatı: custom (`pg_dump --format=custom --create`)
- Həcm: **421473 bayt**
- Dump TOC: **725** element; 55 cədvəl, 15 view, 12 funksiya, 7 trigger, 28 indeks
- SHA-256: `378198c4576ba1ef8bffc1311ede93fc776c73ae21eda75aee6b612a8f7f896a`
- Dump tarixi: 2026-12-24 19:24:14 +04

Dump VM-də `mekteb_app` rolu ilə götürüldü (parol `.env`-dədir);
`sudo` parolu tələb olunmadı. VM-də heç bir məlumat dəyişdirilmədi.

## Mac-da bərpa

- Mac PostgreSQL: **18.7 (Homebrew)**
- Rollar: `mekteb_owner` (NOLOGIN), `mekteb_app` (LOGIN), `mekteb_ro` (LOGIN)
- Bərpa: `pg_restore ... -d postgres --create --exit-on-error backups/vm/mekteb_erp.dump`
- `pg_restore` nəticəsi: **0 xəta**
- Bərpa sonrası baza: sahibi `mekteb_owner`; encoding UTF8; ICU `az-Latn-AZ`;
  collate/ctype `C.UTF-8`; sxem sahibi `mekteb_owner`

## Yoxlama nəticələri

- `scripts/yoxlama_02.py`: **78 PASS, 0 FAIL**
- `baza/200_checks.sql`: **85 yoxlama, `failed_checks = 0`**
- VM ilə Mac-da bütün **55 cədvəlin sətir sayları eynidir**
- 55 cədvəl, 15 view, 12 funksiya, 7 trigger, 28 `idx_` indeksi, 54 sequence
- 1000 şagird, 64 müəllim, 2000 valideyn, 516 class_subject, 1131 dərs yazısı
- 0 sinif, müəllim və otaq konflikti
- 3 default ACL qaydası; 124 cədvəl/view/sequence obyekti `mekteb_owner`-a aiddir
- `mekteb_app`: bütün cədvəllərdə SELECT/INSERT/UPDATE/DELETE;
  `mekteb_ro`: yalnız SELECT; heç bir mekteb rolu superuser deyil

## Təmizlik

Real dump-dan əvvəl sınaq üçün qurulmuş `mekteb_erp_smoke` adlı test bazası və
test dump-u silindi. Bərpa real VM dump-undan edildi.

VM-dəki köhnə layihə qovluqları və baza hələ silinməyib. Bu, ayrıca qərar
tələb edir.
