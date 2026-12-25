"""Giriş və icazə yoxlaması üçün dekoratorlar."""
from functools import wraps
from flask import abort, g, redirect, request, url_for


def login_required(view):
    """İstifadəçi girməyibsə, login səhifəsinə göndər."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not g.get("user"):
            return redirect(url_for("auth.login", next=request.full_path))
        return view(*args, **kwargs)
    return wrapped


def permission_required(permission):
    """İstifadəçidə konkret icazə yoxdursa, 403 qaytar."""
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if not g.get("user"):
                return redirect(url_for("auth.login", next=request.full_path))
            if permission not in g.user.get("permissions", []) and g.user.get("role_code") != "admin":
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorator
