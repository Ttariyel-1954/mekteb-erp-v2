"""Dərs 10 — React üçün read-only JSON API (v1).

Bütün endpoint-lər sessiya tələb edir. Autentifikasiya olunmayanda
HTML login səhifəsinə redirect əvəzinə 401 JSON qaytarılır ki,
`fetch` nəticəsi proqram tərəfindən düzgün emal olunsun.
"""
from functools import wraps

from flask import Blueprint, g, jsonify, request

from .db import query

api_bp = Blueprint("api", __name__, url_prefix="/api/v1")

ALLOWED_STATUSES = ("active", "inactive", "graduated", "transferred", "expelled")
DEFAULT_PER_PAGE = 8
MAX_PER_PAGE = 50


def _error(code, message, status):
    return jsonify({"error": code, "message": message}), status


def api_login_required(permission=None):
    """API üçün giriş/icazə dekoratoru — redirect yox, JSON 401/403."""
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            user = g.get("user")
            if not user:
                return _error("auth_required", "Bu endpoint üçün giriş lazımdır.", 401)
            if permission and permission not in (user.get("permissions") or []) and user.get("role_code") != "admin":
                return _error("forbidden", f"'{permission}' icazəsi yoxdur.", 403)
            return view(*args, **kwargs)
        return wrapped
    return decorator


@api_bp.after_request
def _api_no_store(response):
    response.headers["Cache-Control"] = "no-store"
    return response


@api_bp.get("/me")
@api_login_required()
def api_me():
    user = g.user
    return jsonify({
        "user": {
            "id": user["id"],
            "username": user["username"],
            "full_name": user["full_name"],
            "role_code": user["role_code"],
            "permissions": sorted(str(p) for p in (user.get("permissions") or [])),
        }
    })


@api_bp.get("/stats")
@api_login_required()
def api_stats():
    row = query(
        """
        SELECT
          (SELECT count(*) FROM mekteb.students WHERE status = 'active') AS students,
          (SELECT count(*) FROM mekteb.teachers WHERE is_active) AS teachers,
          (SELECT count(*) FROM mekteb.classes WHERE is_active) AS classes,
          (SELECT count(*) FROM mekteb.guardians WHERE is_active) AS guardians,
          (SELECT count(*) FROM mekteb.timetable_entries) AS timetable
        """,
        one=True,
    )
    return jsonify({"stats": row})


@api_bp.get("/students")
@api_login_required("students.view")
def api_students():
    q = request.args.get("q", "").strip()
    if len(q) > 80:
        return _error("validation", "Axtarış sorğusu 80 simvoldan uzun ola bilməz.", 400)

    status = request.args.get("status", "").strip()
    if status and status not in ALLOWED_STATUSES:
        return _error("validation", "Status düzgün deyil.", 400)

    class_id = request.args.get("class_id", type=int)
    page = request.args.get("page", type=int) or 1
    per_page = request.args.get("per_page", type=int) or DEFAULT_PER_PAGE
    page = max(1, page)
    per_page = max(1, min(per_page, MAX_PER_PAGE))

    where = []
    params = []
    if q:
        like = f"%{q}%"
        where.append("(s.first_name ILIKE %s OR s.last_name ILIKE %s OR s.national_id ILIKE %s OR (s.first_name || ' ' || s.last_name) ILIKE %s)")
        params.extend([like, like, like, like])
    if status:
        where.append("s.status = %s")
        params.append(status)
    if class_id:
        where.append("s.class_id = %s")
        params.append(class_id)
    where_sql = (" WHERE " + " AND ".join(where)) if where else ""

    total = query(
        "SELECT count(*) AS n FROM mekteb.students s "
        "LEFT JOIN mekteb.classes c ON c.id = s.class_id" + where_sql,
        params,
        one=True,
    )["n"]

    rows = query(
        """
        SELECT s.id, s.first_name, s.last_name, s.national_id, s.status,
               s.email, c.name AS class_name
        FROM mekteb.students s
        LEFT JOIN mekteb.classes c ON c.id = s.class_id
        """ + where_sql + """
        ORDER BY s.last_name, s.first_name, s.id
        LIMIT %s OFFSET %s
        """,
        params + [per_page, (page - 1) * per_page],
    )

    pages = max(1, (total + per_page - 1) // per_page)
    return jsonify({
        "items": [
            {
                "id": row["id"],
                "first_name": row["first_name"],
                "last_name": row["last_name"],
                "national_id": row["national_id"],
                "status": row["status"],
                "email": row["email"],
                "class_name": row["class_name"],
            }
            for row in rows
        ],
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": pages,
        "q": q,
        "status": status,
    })
