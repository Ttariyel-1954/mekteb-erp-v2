"""Müəllimlər: siyahı, axtarış və detallar."""
from flask import Blueprint, abort, render_template, request

from .db import query
from .decorators import login_required

teachers_bp = Blueprint("teachers", __name__, url_prefix="/teachers")


@teachers_bp.route("/")
@login_required
def list_teachers():
    q = request.args.get("q", "").strip()
    like = f"%{q}%"
    teachers = query(
        """
        SELECT
          t.id, t.first_name, t.last_name, t.position,
          d.name AS department_name,
          count(cs.id) AS class_subject_count,
          COALESCE(sum(cs.weekly_hours), 0) AS weekly_hours
        FROM mekteb.teachers t
        LEFT JOIN mekteb.departments d ON d.id = t.department_id
        LEFT JOIN mekteb.class_subjects cs ON cs.teacher_id = t.id AND cs.is_active
        WHERE (%s = '' OR t.last_name ILIKE %s OR t.first_name ILIKE %s)
        GROUP BY t.id, t.first_name, t.last_name, t.position, d.name
        ORDER BY t.last_name, t.first_name
        LIMIT 100
        """,
        (q, like, like),
    )
    return render_template("teachers/list.html", teachers=teachers, q=q)


@teachers_bp.route("/<int:teacher_id>")
@login_required
def teacher_detail(teacher_id):
    teacher = query(
        """
        SELECT t.*, d.name AS department_name
        FROM mekteb.teachers t
        LEFT JOIN mekteb.departments d ON d.id = t.department_id
        WHERE t.id = %s
        """,
        (teacher_id,),
        one=True,
    )
    if not teacher:
        abort(404)

    subjects = query(
        """
        SELECT c.name AS class_name, s.name AS subject_name, cs.weekly_hours
        FROM mekteb.class_subjects cs
        JOIN mekteb.classes c ON c.id = cs.class_id
        JOIN mekteb.subjects s ON s.id = cs.subject_id
        WHERE cs.teacher_id = %s AND cs.is_active
        ORDER BY c.name, s.name
        """,
        (teacher_id,),
    )
    timetable = query(
        """
        SELECT day_of_week, period_no, class_name, subject_name, room_name
        FROM mekteb.v_teacher_timetable
        WHERE teacher_id = %s
        ORDER BY day_of_week, period_no
        """,
        (teacher_id,),
    )
    return render_template(
        "teachers/detail.html",
        teacher=teacher,
        subjects=subjects,
        timetable=timetable,
    )
