"""Şagirdlər: siyahı, axtarış, filtr, detallar və CRUD."""
import psycopg
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from .db import query
from .decorators import permission_required

students_bp = Blueprint("students", __name__, url_prefix="/students")

PAGE_SIZE = 25
ALLOWED_STATUSES = ("active", "inactive", "graduated", "transferred", "expelled")


def _classes():
    return query("SELECT id, name FROM mekteb.classes WHERE is_active ORDER BY name")


def _form_data():
    keys = ["first_name", "last_name", "father_name", "gender", "birth_date",
            "national_id", "class_id", "status", "address", "phone", "email"]
    return {key: request.form.get(key, "").strip() for key in keys}


def _validate(data):
    errors = []
    if not data["first_name"]:
        errors.append("Ad boş ola bilməz.")
    if not data["last_name"]:
        errors.append("Soyad boş ola bilməz.")
    if not data["father_name"]:
        errors.append("Ata adı boş ola bilməz.")
    if data["gender"] not in ("M", "F"):
        errors.append("Cinsiyyət M və ya F olmalıdır.")
    if data["status"] and data["status"] not in ALLOWED_STATUSES:
        errors.append("Status düzgün deyil.")
    if data["class_id"] and not data["class_id"].isdigit():
        errors.append("Sinif seçimi düzgün deyil.")
    return errors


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


@students_bp.route("/new", methods=["GET", "POST"])
@permission_required("students.edit")
def student_new():
    classes = _classes()

    if request.method == "POST":
        data = _form_data()
        errors = _validate(data)
        if errors:
            for error in errors:
                flash(error, "danger")
            return render_template("students/form.html", student=data, classes=classes, mode="new")

        class_id = int(data["class_id"]) if data["class_id"].isdigit() else None
        try:
            row = query(
                """
                INSERT INTO mekteb.students
                  (first_name, last_name, father_name, gender, birth_date,
                   national_id, class_id, admission_date, status,
                   address, phone, email)
                VALUES (%s, %s, %s, %s, %s, %s, %s, CURRENT_DATE, %s, %s, %s, %s)
                RETURNING id
                """,
                (
                    data["first_name"], data["last_name"], data["father_name"],
                    data["gender"], data["birth_date"] or None,
                    data["national_id"] or None, class_id,
                    data["status"] or "active",
                    data["address"] or None, data["phone"] or None, data["email"] or None,
                ),
                one=True,
            )
        except psycopg.errors.UniqueViolation:
            flash("Bu şəxsiyyət nömrəsi (national_id) artıq mövcuddur.", "danger")
            return render_template("students/form.html", student=data, classes=classes, mode="new")

        flash("Şagird uğurla yaradıldı.", "success")
        return redirect(url_for("students.student_detail", student_id=row["id"]))

    return render_template("students/form.html", student={}, classes=classes, mode="new")


@students_bp.route("/<int:student_id>")
@permission_required("students.view")
def student_detail(student_id):
    student = query(
        """
        SELECT s.*, c.name AS class_name, gl.name AS grade_name
        FROM mekteb.students s
        LEFT JOIN mekteb.classes c ON c.id = s.class_id
        LEFT JOIN mekteb.grade_levels gl ON gl.id = c.grade_level_id
        WHERE s.id = %s
        """,
        (student_id,),
        one=True,
    )
    if not student:
        abort(404)

    guardians = query(
        """
        SELECT g.*, sg.relation, sg.is_primary, sg.can_pickup
        FROM mekteb.student_guardians sg
        JOIN mekteb.guardians g ON g.id = sg.guardian_id
        WHERE sg.student_id = %s
        ORDER BY sg.is_primary DESC, g.last_name, g.first_name
        """,
        (student_id,),
    )
    attendance = query(
        "SELECT * FROM mekteb.v_student_attendance_summary WHERE student_id = %s",
        (student_id,),
        one=True,
    )
    grades = query(
        """
        SELECT t.name AS term_name, count(g.id) AS grade_count,
               round(avg(g.score), 2) AS average_score
        FROM mekteb.grades g
        JOIN mekteb.terms t ON t.id = g.term_id
        WHERE g.student_id = %s
        GROUP BY t.id, t.name, t.start_date
        ORDER BY t.start_date
        """,
        (student_id,),
    )
    return render_template(
        "students/detail.html",
        student=student,
        guardians=guardians,
        attendance=attendance,
        grades=grades,
    )


@students_bp.route("/<int:student_id>/edit", methods=["GET", "POST"])
@permission_required("students.edit")
def student_edit(student_id):
    student = query("SELECT * FROM mekteb.students WHERE id = %s", (student_id,), one=True)
    if not student:
        abort(404)

    classes = _classes()

    if request.method == "POST":
        data = _form_data()
        errors = _validate(data)
        if errors:
            for error in errors:
                flash(error, "danger")
            data["id"] = student_id
            return render_template("students/form.html", student=data, classes=classes, mode="edit")

        class_id = int(data["class_id"]) if data["class_id"].isdigit() else None
        try:
            query(
                """
                UPDATE mekteb.students
                SET first_name = %s, last_name = %s, father_name = %s,
                    gender = %s, birth_date = %s, national_id = %s,
                    class_id = %s, status = %s, address = %s, phone = %s, email = %s
                WHERE id = %s
                RETURNING id
                """,
                (
                    data["first_name"], data["last_name"], data["father_name"],
                    data["gender"], data["birth_date"] or None,
                    data["national_id"] or None, class_id,
                    data["status"] or student["status"],
                    data["address"] or None, data["phone"] or None, data["email"] or None,
                    student_id,
                ),
                one=True,
            )
        except psycopg.errors.UniqueViolation:
            flash("Bu şəxsiyyət nömrəsi (national_id) artıq mövcuddur.", "danger")
            data["id"] = student_id
            return render_template("students/form.html", student=data, classes=classes, mode="edit")

        flash("Şagird məlumatı yeniləndi.", "success")
        return redirect(url_for("students.student_detail", student_id=student_id))

    return render_template("students/form.html", student=student, classes=classes, mode="edit")


@students_bp.post("/<int:student_id>/deactivate")
@permission_required("students.edit")
def student_deactivate(student_id):
    student = query("SELECT id FROM mekteb.students WHERE id = %s", (student_id,), one=True)
    if not student:
        abort(404)

    query(
        "UPDATE mekteb.students SET status = 'inactive' WHERE id = %s RETURNING id",
        (student_id,),
        one=True,
    )
    flash("Şagird deaktiv edildi. Məlumatları silinmədi.", "warning")
    return redirect(url_for("students.student_detail", student_id=student_id))
