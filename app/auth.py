"""Giriş, çıxış və istifadəçi sessiyası."""
from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for

from .db import query

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if g.get("user"):
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = query(
            """
            SELECT
              u.id,
              u.username,
              u.full_name,
              r.code AS role_code,
              COALESCE(array_agg(p.code) FILTER (WHERE p.code IS NOT NULL), '{}') AS permissions
            FROM mekteb.users u
            JOIN mekteb.roles r ON r.id = u.role_id
            LEFT JOIN mekteb.role_permissions rp ON rp.role_id = r.id
            LEFT JOIN mekteb.permissions p ON p.id = rp.permission_id
            WHERE u.username = %s
              AND u.is_active = true
              AND u.password_hash = crypt(%s, u.password_hash)
            GROUP BY u.id, u.username, u.full_name, r.code
            """,
            (username, password),
            one=True,
        )

        if user:
            session.clear()
            session["user_id"] = user["id"]
            flash(f"Xoş gəldiniz, {user['full_name']}!", "success")
            next_url = request.args.get("next") or url_for("main.dashboard")
            if not next_url.startswith("/"):
                next_url = url_for("main.dashboard")
            return redirect(next_url)

        flash("İstifadəçi adı və ya parol səhvdir.", "danger")

    return render_template("login.html")


@auth_bp.post("/logout")
def logout():
    session.clear()
    flash("Sistemdən çıxış etdiniz.", "info")
    return redirect(url_for("auth.login"))
