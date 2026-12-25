"""Siniflər: siyahı, şagird siyahısı və fənn təyinatı."""
from flask import Blueprint, abort, render_template

from .db import query
from .decorators import login_required

classes_bp = Blueprint("classes", __name__, url_prefix="/classes")


@classes_bp.route("/")
@login_required
def list_classes():
    classes = query(
        """
        SELECT
          c.id, c.name, gl.level_no, gl.name AS grade_name, c.capacity,
          count(s.id) FILTER (WHERE s.status = 'active') AS student_count,
          t.first_name || ' ' || t.last_name AS homeroom_teacher
        FROM mekteb.classes c
        JOIN mekteb.grade_levels gl ON gl.id = c.grade_level_id
        LEFT JOIN mekteb.teachers t ON t.id = c.homeroom_teacher_id
        LEFT JOIN mekteb.students s ON s.class_id = c.id
        WHERE c.is_active
        GROUP BY c.id, c.name, gl.level_no, gl.name, c.capacity, t.first_name, t.last_name
        ORDER BY gl.level_no, c.name
        """
    )
    return render_template("classes/list.html", classes=classes)


@classes_bp.route("/<int:class_id>")
@login_required
def class_detail(class_id):
    cls = query(
        """
        SELECT
          c.id, c.name, gl.name AS grade_name, c.capacity,
          t.first_name || ' ' || t.last_name AS homeroom_teacher
        FROM mekteb.classes c
        JOIN mekteb.grade_levels gl ON gl.id = c.grade_level_id
        LEFT JOIN mekteb.teachers t ON t.id = c.homeroom_teacher_id
        WHERE c.id = %s
        """,
        (class_id,),
        one=True,
    )
    if not cls:
        abort(404)

    students = query(
        """
        SELECT id, first_name, last_name, status
        FROM mekteb.students
        WHERE class_id = %s
        ORDER BY last_name, first_name
        """,
        (class_id,),
    )
    subjects = query(
        """
        SELECT s.name AS subject_name,
               t.first_name || ' ' || t.last_name AS teacher_name,
               cs.weekly_hours
        FROM mekteb.class_subjects cs
        JOIN mekteb.subjects s ON s.id = cs.subject_id
        JOIN mekteb.teachers t ON t.id = cs.teacher_id
        WHERE cs.class_id = %s AND cs.is_active
        ORDER BY s.name
        """,
        (class_id,),
    )
    return render_template(
        "classes/detail.html",
        cls=cls,
        students=students,
        subjects=subjects,
    )
