"""Şagirdlər: siyahı, axtarış, filtr və səhifələmə — Dərs 03."""
from flask import Blueprint, render_template, request

from .db import query
from .decorators import permission_required

students_bp = Blueprint("students", __name__, url_prefix="/students")

PAGE_SIZE = 25
ALLOWED_STATUSES = ("active", "inactive", "graduated", "transferred", "expelled")


def _classes():
    return query("SELECT id, name FROM mekteb.classes WHERE is_active ORDER BY name")


@students_bp.route("/")
@permission_required("students.view")
def list_students():
    q = request.args.get("q", "").strip()
    class_id = request.args.get("class_id", "").strip()
    status = request.args.get("status", "").strip()
    try:
        page = max(1, int(request.args.get("page", "1")))
    except ValueError:
        page = 1

    class_filter = int(class_id) if class_id.isdigit() else 0
    like = f"%{q}%"
    where = [
        "(%s = '' OR s.last_name ILIKE %s OR s.first_name ILIKE %s OR s.national_id ILIKE %s)",
        "(%s = 0 OR s.class_id = %s)",
        "(%s = '' OR s.status = %s)",
    ]
    params = [q, like, like, like, class_filter, class_filter, status, status]

    total = query(
        "SELECT count(*) AS n FROM mekteb.students s WHERE " + " AND ".join(where),
        params,
        one=True,
    )["n"]

    students = query(
        """
        SELECT
          s.id, s.first_name, s.last_name, s.father_name,
          s.national_id, s.status,
          c.name AS class_name, gl.name AS grade_name
        FROM mekteb.students s
        LEFT JOIN mekteb.classes c ON c.id = s.class_id
        LEFT JOIN mekteb.grade_levels gl ON gl.id = c.grade_level_id
        WHERE """ + " AND ".join(where) + """
        ORDER BY s.last_name, s.first_name
        LIMIT %s OFFSET %s
        """,
        params + [PAGE_SIZE, (page - 1) * PAGE_SIZE],
    )

    pages = max(1, (total + PAGE_SIZE - 1) // PAGE_SIZE)
    return render_template(
        "students/list.html",
        students=students,
        classes=_classes(),
        q=q,
        class_id=class_id,
        status=status,
        page=page,
        pages=pages,
        total=total,
    )
