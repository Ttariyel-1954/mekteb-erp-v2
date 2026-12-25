"""Dərs cədvəli: həftəlik şəbəkə, HTMX filtri və təhlükəsiz CRUD."""
import psycopg
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from .db import query
from .decorators import permission_required

timetable_bp = Blueprint("timetable", __name__, url_prefix="/timetable")

DAYS = [
    (1, "Bazar ertəsi"),
    (2, "Çərşənbə axşamı"),
    (3, "Çərşənbə"),
    (4, "Cümə axşamı"),
    (5, "Cümə"),
]
PERIODS = list(range(1, 9))
PERIOD_COUNT = len(PERIODS)
DAY_NAMES = dict(DAYS)


def _as_int(value):
    """Mətn formasındakı ədədi int-ə çevir; alınmasa None qaytar."""
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return None


def _active_year():
    year = query(
        """
        SELECT id, name
        FROM mekteb.academic_years
        WHERE is_active
        ORDER BY id DESC
        LIMIT 1
        """,
        one=True,
    )
    if not year:
        abort(500)
    return year


def _classes():
    return query(
        """
        SELECT c.id, c.name, gl.level_no
        FROM mekteb.classes c
        JOIN mekteb.grade_levels gl ON gl.id = c.grade_level_id
        WHERE c.is_active
        ORDER BY gl.level_no, c.name
        """
    )


def _teachers():
    return query(
        """
        SELECT id, first_name, last_name,
               first_name || ' ' || last_name AS full_name
        FROM mekteb.teachers
        WHERE is_active
        ORDER BY last_name, first_name
        """
    )


def _rooms():
    return query(
        """
        SELECT id, name, building, floor
        FROM mekteb.rooms
        WHERE is_active
        ORDER BY name
        """
    )


def _class_subjects():
    return query(
        """
        SELECT
          cs.id, cs.weekly_hours, cs.class_id, cs.teacher_id,
          c.name AS class_name,
          s.name AS subject_name,
          t.first_name || ' ' || t.last_name AS teacher_name
        FROM mekteb.class_subjects cs
        JOIN mekteb.classes c ON c.id = cs.class_id
        JOIN mekteb.grade_levels gl ON gl.id = c.grade_level_id
        JOIN mekteb.subjects s ON s.id = cs.subject_id
        JOIN mekteb.teachers t ON t.id = cs.teacher_id
        WHERE cs.is_active AND c.is_active AND t.is_active
        ORDER BY gl.level_no, c.name, s.name
        """
    )


def _read_filters():
    """URL-dən görünüş, sinif, müəllim və gün filtrini oxu."""
    view = request.args.get("view", "class")
    if view not in ("class", "teacher"):
        view = "class"
    class_id = _as_int(request.args.get("class_id"))
    teacher_id = _as_int(request.args.get("teacher_id"))
    day = _as_int(request.args.get("day"))
    if day not in DAY_NAMES:
        day = None
    return view, class_id, teacher_id, day


def _schedule_context():
    """Filtrlərə uyğun şəbəkə, başlıq və həftəlik yük saylarını hazırla."""
    year = _active_year()
    classes = _classes()
    teachers = _teachers()
    view, class_id, teacher_id, day = _read_filters()

    class_ids = {row["id"] for row in classes}
    teacher_ids = {row["id"] for row in teachers}
    if class_id not in class_ids:
        class_id = classes[0]["id"] if classes else None
    if teacher_id not in teacher_ids:
        teacher_id = teachers[0]["id"] if teachers else None

    selected_class = next((row for row in classes if row["id"] == class_id), None)
    selected_teacher = next((row for row in teachers if row["id"] == teacher_id), None)
    if view == "class" and selected_class is None:
        abort(404)
    if view == "teacher" and selected_teacher is None:
        abort(404)

    sql = """
        SELECT
          te.id, te.day_of_week, te.period_no,
          te.class_subject_id, te.room_id,
          c.id AS class_id, c.name AS class_name,
          s.name AS subject_name,
          t.id AS teacher_id,
          t.first_name || ' ' || t.last_name AS teacher_name,
          r.name AS room_name
        FROM mekteb.timetable_entries te
        JOIN mekteb.classes c ON c.id = te.class_id
        JOIN mekteb.class_subjects cs ON cs.id = te.class_subject_id
        JOIN mekteb.subjects s ON s.id = cs.subject_id
        JOIN mekteb.teachers t ON t.id = te.teacher_id
        LEFT JOIN mekteb.rooms r ON r.id = te.room_id
        WHERE te.academic_year_id = %s
    """
    params = [year["id"]]
    if view == "class":
        sql += " AND te.class_id = %s"
        params.append(class_id)
    else:
        sql += " AND te.teacher_id = %s"
        params.append(teacher_id)
    if day:
        sql += " AND te.day_of_week = %s"
        params.append(day)
    sql += " ORDER BY te.day_of_week, te.period_no"
    entries = query(sql, params)

    shown_days = [d for d in DAYS if day is None or d[0] == day]
    grid = {d: {p: None for p in PERIODS} for d, _ in shown_days}
    for entry in entries:
        if entry["day_of_week"] in grid:
            grid[entry["day_of_week"]][entry["period_no"]] = entry

    if view == "class":
        planned = query(
            """
            SELECT COALESCE(sum(weekly_hours), 0) AS n
            FROM mekteb.class_subjects
            WHERE class_id = %s AND is_active
            """,
            (class_id,),
            one=True,
        )["n"]
        actual = query(
            """
            SELECT count(*) AS n
            FROM mekteb.timetable_entries
            WHERE academic_year_id = %s AND class_id = %s
            """,
            (year["id"], class_id),
            one=True,
        )["n"]
        title = f"{selected_class['name']} — həftəlik dərs cədvəli"
    else:
        planned = query(
            """
            SELECT COALESCE(sum(weekly_hours), 0) AS n
            FROM mekteb.class_subjects
            WHERE teacher_id = %s AND is_active
            """,
            (teacher_id,),
            one=True,
        )["n"]
        actual = query(
            """
            SELECT count(*) AS n
            FROM mekteb.timetable_entries
            WHERE academic_year_id = %s AND teacher_id = %s
            """,
            (year["id"], teacher_id),
            one=True,
        )["n"]
        title = f"{selected_teacher['full_name']} — həftəlik dərs cədvəli"

    return {
        "year": year,
        "classes": classes,
        "teachers": teachers,
        "view": view,
        "class_id": class_id,
        "teacher_id": teacher_id,
        "day": day,
        "selected_class": selected_class,
        "selected_teacher": selected_teacher,
        "shown_days": shown_days,
        "grid": grid,
        "periods": PERIODS,
        "day_names": DAY_NAMES,
        "title": title,
        "planned": int(planned),
        "actual": int(actual),
        "free_slots": PERIOD_COUNT * len(DAYS) - int(actual),
    }


@timetable_bp.route("/")
@permission_required("timetable.view")
def index():
    return render_template("timetable/list.html", **_schedule_context())


@timetable_bp.route("/grid")
@permission_required("timetable.view")
def grid():
    """HTMX və ya fetch üçün yalnız cədvəl hissəsi."""
    return render_template("timetable/_grid.html", **_schedule_context())


def _form_data():
    keys = ("class_subject_id", "day_of_week", "period_no", "room_id")
    return {key: request.form.get(key, "").strip() for key in keys}


def _validate(data):
    """Formanı yoxla. Xətalar siyahısı və class_subject sətri qaytar."""
    errors = []
    day = _as_int(data["day_of_week"])
    period = _as_int(data["period_no"])
    room_id = _as_int(data["room_id"]) if data["room_id"] else None

    if day not in DAY_NAMES:
        errors.append("Həftə günü 1–5 aralığında olmalıdır.")
    if period not in PERIODS:
        errors.append("Dərs saatı 1–8 aralığında olmalıdır.")

    if data["room_id"] and room_id is None:
        errors.append("Otaq seçimi düzgün deyil.")
    elif room_id is not None:
        room = query(
            "SELECT id FROM mekteb.rooms WHERE id = %s AND is_active",
            (room_id,),
            one=True,
        )
        if not room:
            errors.append("Seçilmiş otaq aktiv deyil.")

    cs_id = _as_int(data["class_subject_id"])
    class_subject = None
    if cs_id is None:
        errors.append("Fənn təyinatı seçilməlidir.")
    else:
        class_subject = query(
            """
            SELECT cs.id, cs.class_id, cs.teacher_id
            FROM mekteb.class_subjects cs
            JOIN mekteb.classes c ON c.id = cs.class_id
            JOIN mekteb.teachers t ON t.id = cs.teacher_id
            WHERE cs.id = %s AND cs.is_active AND c.is_active AND t.is_active
            """,
            (cs_id,),
            one=True,
        )
        if not class_subject:
            errors.append("Seçilmiş fənn təyinatı aktiv deyil.")

    return errors, class_subject, day, period, room_id


def _form_lookups():
    return {
        "class_subjects": _class_subjects(),
        "rooms": _rooms(),
        "days": DAYS,
        "periods": PERIODS,
    }


def _conflict_message(exc):
    """Trigger-in Azərbaycanca mesajını təhlükəsiz şəkildə götür."""
    return exc.diag.message_primary or "Bu saat üçün konflikt var."


@timetable_bp.route("/new", methods=["GET", "POST"])
@permission_required("timetable.edit")
def entry_new():
    if request.method == "POST":
        data = _form_data()
        errors, class_subject, day, period, room_id = _validate(data)
        if errors:
            for error in errors:
                flash(error, "danger")
            return render_template(
                "timetable/form.html",
                mode="new", data=data, entry_id=None, **_form_lookups(),
            )

        year = _active_year()
        try:
            entry = query(
                """
                INSERT INTO mekteb.timetable_entries
                  (academic_year_id, class_id, class_subject_id, teacher_id,
                   room_id, day_of_week, period_no)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING id
                """,
                (
                    year["id"], class_subject["class_id"],
                    class_subject["id"], class_subject["teacher_id"],
                    room_id, day, period,
                ),
                one=True,
            )
        except psycopg.errors.UniqueViolation as exc:
            flash(_conflict_message(exc), "danger")
            return render_template(
                "timetable/form.html",
                mode="new", data=data, entry_id=None, **_form_lookups(),
            )

        flash(f"Dərs cədvələ əlavə edildi (№{entry['id']}).", "success")
        return redirect(url_for(
            "timetable.index", view="class",
            class_id=class_subject["class_id"], day=day,
        ))

    # Boş xanadan gələn link gün, saat və o sinfin otağını əvvəlcədən doldura bilər.
    data = {
        "class_subject_id": "",
        "day_of_week": str(_as_int(request.args.get("day")) if _as_int(request.args.get("day")) in DAY_NAMES else 1),
        "period_no": str(_as_int(request.args.get("period")) if _as_int(request.args.get("period")) in PERIODS else 1),
        "room_id": "",
    }
    class_id = _as_int(request.args.get("class_id"))
    if class_id is not None:
        cls = query(
            "SELECT room_id FROM mekteb.classes WHERE id = %s AND is_active",
            (class_id,),
            one=True,
        )
        if cls and cls["room_id"]:
            data["room_id"] = str(cls["room_id"])

    return render_template(
        "timetable/form.html", mode="new", data=data, entry_id=None, **_form_lookups(),
    )


def _entry_or_404(entry_id):
    entry = query(
        """
        SELECT te.id, te.academic_year_id, te.class_subject_id,
               te.day_of_week, te.period_no, te.room_id,
               cs.class_id, cs.teacher_id
        FROM mekteb.timetable_entries te
        JOIN mekteb.class_subjects cs ON cs.id = te.class_subject_id
        WHERE te.id = %s
        """,
        (entry_id,),
        one=True,
    )
    if not entry:
        abort(404)
    if entry["academic_year_id"] != _active_year()["id"]:
        abort(404)
    return entry


@timetable_bp.route("/<int:entry_id>/edit", methods=["GET", "POST"])
@permission_required("timetable.edit")
def entry_edit(entry_id):
    entry = _entry_or_404(entry_id)

    if request.method == "POST":
        data = _form_data()
        errors, class_subject, day, period, room_id = _validate(data)
        if errors:
            for error in errors:
                flash(error, "danger")
            return render_template(
                "timetable/form.html",
                mode="edit", data=data, entry_id=entry_id, **_form_lookups(),
            )

        try:
            query(
                """
                UPDATE mekteb.timetable_entries
                SET class_subject_id = %s, class_id = %s, teacher_id = %s,
                    room_id = %s, day_of_week = %s, period_no = %s
                WHERE id = %s AND academic_year_id = %s
                RETURNING id
                """,
                (
                    class_subject["id"], class_subject["class_id"],
                    class_subject["teacher_id"], room_id, day, period,
                    entry_id, entry["academic_year_id"],
                ),
                one=True,
            )
        except psycopg.errors.UniqueViolation as exc:
            flash(_conflict_message(exc), "danger")
            return render_template(
                "timetable/form.html",
                mode="edit", data=data, entry_id=entry_id, **_form_lookups(),
            )

        flash("Dərs cədvəli yeniləndi.", "success")
        return redirect(url_for(
            "timetable.index", view="class",
            class_id=class_subject["class_id"], day=day,
        ))

    return render_template(
        "timetable/form.html", mode="edit", data=entry, entry_id=entry_id,
        **_form_lookups(),
    )


@timetable_bp.post("/<int:entry_id>/delete")
@permission_required("timetable.edit")
def entry_delete(entry_id):
    entry = _entry_or_404(entry_id)
    deleted = query(
        "DELETE FROM mekteb.timetable_entries WHERE id = %s RETURNING id",
        (entry_id,),
        one=True,
    )
    if not deleted:
        abort(404)
    flash("Dərs cədvəldən silindi.", "warning")
    return redirect(url_for(
        "timetable.index", view="class",
        class_id=entry["class_id"], day=entry["day_of_week"],
    ))
