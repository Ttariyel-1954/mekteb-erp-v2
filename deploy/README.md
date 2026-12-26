# Dərs 07 — VM deploy faylları

Bu qovluq Ubuntu VM-də tətbiqi systemd + Nginx + HTTPS ilə işlətmək üçündür.

- `mekteb-erp.service` — Gunicorn xidməti (`wsgi:application`).
- `mekteb-erp.http.conf` — əvvəl HTTP ilə yoxlama üçün Nginx saytı.
- `mekteb-erp.nginx.conf` — HTTP → HTTPS yönləndirməsi + reverse proxy.
- `sertifikat_yarat_07.sh` — daxili CA və `mekteb-erp.local` sertifikatı.

Quraşdırma sırası Dərs 07 səhifəsində m5–m8-də addım-addım verilib.
Bütün `sudo` əmrləri VM SSH sessiyasında işlədilir; Mac-da yox.
