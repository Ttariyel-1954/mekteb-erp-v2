"""Əsas səhifə və sağlamlıq yoxlaması."""
from flask import Blueprint, jsonify, render_template

from .db import query
from .decorators import login_required

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
@login_required
def dashboard():
    counts = query(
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
    upcoming = query(
        """
        SELECT exam_date, start_time, class_name, subject_name, room_name, days_until
        FROM mekteb.v_upcoming_exams
        ORDER BY exam_date, start_time
        LIMIT 5
        """
    )
    return render_template("dashboard.html", counts=counts, upcoming=upcoming)


@main_bp.route("/health")
def health():
    row = query("SELECT 1 AS ok", one=True)
    return jsonify({"status": "ok", "db": bool(row and row["ok"])})
