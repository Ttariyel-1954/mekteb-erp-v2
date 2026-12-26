# Dərs 07 — VM-ə deploy qeydləri

- Tarix: 26 dekabr 2026
- VM: UTM `Teze-VM`, host `linux-lab`, IP `192.168.252.7`, istifadəçi `tariyel`.
- OS: Ubuntu aarch64; Python 3.14.4; Gunicorn 27.0.1; Nginx 1.28.3.
- PostgreSQL aktiv; DB `mekteb_erp`, istifadəçi `mekteb_app`, 1000 şagird, 1131 cədvəl yazısı.
- VM-də köhnə deploy qalıqları var: `mekteb-erp.service` (8000, `wsgi:app`), `mekteb.service` (5001),
  Nginx saytları `mekteb-erp` və `mekteb`.
- D07 deploy faylları hazırdır: `deploy/mekteb-erp.service` (`wsgi:application`),
  `deploy/mekteb-erp.http.conf`, `deploy/mekteb-erp.nginx.conf`, `deploy/sertifikat_yarat_07.sh`.
- VM-də icra `sudo` tələb edir; D07 dərsindəki m1–m9 addımları VM SSH sessiyasında edilir.
- Yeni service xətti: `mekteb-erp.service` (`wsgi:application`), Nginx 443 → 127.0.0.1:8000,
  daxili CA `/etc/mekteb-ssl/`, SAN: `mekteb-erp.local`, `localhost`, `127.0.0.1`, `192.168.252.7`.
- Validator: `scripts/yoxlama_07.py` — nəticə: 103 PASS, 0 FAIL.

- DB dump: `.pgpass`-da `mekteb_app` yoxdur; `PGPASSWORD` .env-dəki `DB_PASSWORD`-dan götürülür, sonra `unset PGPASSWORD`.

- VM CA anbarı: `/etc/ca-certificates.conf` boş idi (112 Mozilla kökü); bərpa: `find ... > /etc/ca-certificates.conf` + `update-ca-certificates --fresh`.
- Remote URL: `git@github.com:Ttariyel-1954/mekteb-erp-v2.git` (SSH); HTTPS doğrulama CA bərpasından sonra işləyir.

- Bütün kod bloklarının başında terminal göstərilir: VM I terminalı (əsas SSH), VM II terminalı (m4-də curl), Mac terminalı (SSH/HTTPS yoxlamaları).
