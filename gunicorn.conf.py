"""Gunicorn konfiqurasiyası — Mac üzərində istehsal sınağı.

İstifadə:
    .venv/bin/gunicorn -c gunicorn.conf.py wsgi:application
"""

bind = "127.0.0.1:8000"      # yalnız bu Mac-dan əlçatan
workers = 2                   # iki işçi proses
worker_class = "sync"         # sadə, standart işçi növü
timeout = 30                  # bir sorğuya maksimum 30 saniyə
graceful_timeout = 30         # bağlanma üçün 30 saniyə
accesslog = "-"               # giriş jurnalı terminala
errorlog = "-"                # xəta jurnalı terminala
loglevel = "info"
