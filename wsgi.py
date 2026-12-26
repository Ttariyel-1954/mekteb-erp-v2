"""Məktəb ERP üçün WSGI giriş nöqtəsi.

Gunicorn bu faylı belə oxuyur: wsgi:application
`create_app()` çağırışı hər Gunicorn işçi prosesində ayrıca baş verir.
Bu səbəbdən konfiqurasiya, route-lar və DB hovuzu hər prosesə məxsus olur.
"""
from app import create_app

application = create_app()
