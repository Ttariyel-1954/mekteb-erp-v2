"""Flask tətbiqinin fabriki."""
import os
import secrets

from dotenv import load_dotenv
from flask import Flask, abort, g, render_template, request, session

from . import db
from .api import api_bp
from .auth import auth_bp
from .classes import classes_bp
from .main import main_bp
from .students import students_bp
from .teachers import teachers_bp
from .timetable import timetable_bp


def get_csrf_token():
    token = session.get("csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        session["csrf_token"] = token
    return token


def create_app(test_config=None):
    load_dotenv()

    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.getenv("SECRET_KEY", "dev-secret-change-me"),
        DB_HOST=os.getenv("DB_HOST", "127.0.0.1"),
        DB_PORT=os.getenv("DB_PORT", "5432"),
        DB_NAME=os.getenv("DB_NAME", "mekteb_erp"),
        DB_USER=os.getenv("DB_USER", "mekteb_app"),
        DB_PASSWORD=os.getenv("DB_PASSWORD", ""),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )
    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(api_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(students_bp)
    app.register_blueprint(teachers_bp)
    app.register_blueprint(classes_bp)
    app.register_blueprint(timetable_bp)

    @app.before_request
    def load_user():
        g.user = None
        user_id = session.get("user_id")
        if user_id:
            user = db.query(
                """
                SELECT
                  u.id, u.username, u.full_name,
                  r.code AS role_code,
                  COALESCE(array_agg(p.code) FILTER (WHERE p.code IS NOT NULL), '{}') AS permissions
                FROM mekteb.users u
                JOIN mekteb.roles r ON r.id = u.role_id
                LEFT JOIN mekteb.role_permissions rp ON rp.role_id = r.id
                LEFT JOIN mekteb.permissions p ON p.id = rp.permission_id
                WHERE u.id = %s AND u.is_active = true
                GROUP BY u.id, u.username, u.full_name, r.code
                """,
                (user_id,),
                one=True,
            )
            if user:
                g.user = user
            else:
                session.clear()

    @app.before_request
    def csrf_protect():
        if request.method == "POST":
            token = request.form.get("csrf_token", "")
            if not token or token != session.get("csrf_token"):
                abort(400)

    @app.context_processor
    def inject_globals():
        return {"current_user": g.get("user"), "csrf_token": get_csrf_token}

    @app.errorhandler(400)
    def error_400(error):
        return render_template("errors/400.html"), 400

    @app.errorhandler(403)
    def error_403(error):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def error_404(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def error_500(error):
        return render_template("errors/500.html"), 500

    return app

