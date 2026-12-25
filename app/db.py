"""PostgreSQL bağlantı hovuzu və qısa sorğu köməkçiləri."""
import atexit

import psycopg
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool
from flask import current_app, g


def init_app(app):
    """App yaradılanda hovuzu açır və təkrar sorğu funksiyalarını qeyd edir."""
    conninfo = psycopg.conninfo.make_conninfo(
        host=app.config["DB_HOST"],
        port=app.config["DB_PORT"],
        dbname=app.config["DB_NAME"],
        user=app.config["DB_USER"],
        password=app.config["DB_PASSWORD"],
    )
    pool = ConnectionPool(conninfo=conninfo, min_size=1, max_size=5, open=True)
    app.extensions["db_pool"] = pool
    atexit.register(pool.close)

    @app.teardown_appcontext
    def close_db(exc):
        conn = g.pop("db_conn", None)
        if conn is not None:
            app.extensions["db_pool"].putconn(conn)


def get_conn():
    if "db_conn" not in g:
        g.db_conn = current_app.extensions["db_pool"].getconn()
    return g.db_conn


def query(sql, params=(), one=False):
    """SELECT və RETURNING sorğusu. Nəticəni dict kimi qaytarır."""
    conn = get_conn()
    try:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(sql, params)
            rows = cur.fetchall()
        conn.commit()
    except Exception:
        conn.rollback()
        raise

    if one:
        return rows[0] if rows else None
    return rows


def execute(sql, params=()):
    """INSERT/UPDATE/DELETE sorğusu. Nəticə qaytarmır."""
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
        conn.commit()
    except Exception:
        conn.rollback()
        raise
