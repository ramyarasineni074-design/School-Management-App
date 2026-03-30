from functools import wraps
from flask import session, redirect, url_for, flash, jsonify, render_template


def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login first.", "danger")
            return redirect(url_for('auth_bp.login'))
        return f(*args, **kwargs)
    return wrapper


def admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:
            return redirect(url_for('auth_bp.login'))

        if session.get("role") != "admin":
            flash("Access denied. Admin only.", "danger")
            return redirect(url_for('auth_bp.login'))

        return f(*args, **kwargs)

    return wrapper


def teacher_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:
            return redirect(url_for('auth_bp.login'))

        if session.get("role") != "teacher":
            flash("Access denied. Teacher only.", "danger")
            return redirect(url_for('auth_bp.login'))

        return f(*args, **kwargs)

    return wrapper


def student_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:
            return redirect(url_for('auth_bp.login'))

        if session.get("role") != "student":
            flash("Access denied. Student only.", "danger")
            return redirect(url_for('auth_bp.login'))

        return f(*args, **kwargs)

    return wrapper

# ..............try and except handling .................


def handle_exceptions(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        try:
            return f(*args, **kwargs)

        except Exception as e:
            print(" ERROR:", str(e))  # log in console

            # If API request → return JSON
            if "application/json" in (str(f) or ""):
                return jsonify({
                    "success": False,
                    "message": "Something went wrong"
                }), 500

            # If normal page → show error page
            return render_template("common/error.html", error=str(e)), 500

    return wrapper