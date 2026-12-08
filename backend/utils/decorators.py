"""
Role-based authorization decorators for StudyGram API routes.
"""

from functools import wraps
from flask import jsonify
from flask_login import current_user


def student_required(fn):
    """Allow only active, authenticated student accounts (blocks guests and admins)."""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated:
            return jsonify({"error": "Authentication required. Please log in."}), 401
        if getattr(current_user, "is_admin", False):
            return jsonify({"error": "Student account required for this action."}), 403
        if not getattr(current_user, "is_active", True):
            return jsonify({"error": "Your account has been disabled."}), 403
        return fn(*args, **kwargs)
    return wrapper


def admin_required(fn):
    """Allow only authenticated, active administrators (strictly blocks students)."""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated:
            return jsonify({"error": "Administrator authentication required."}), 401
        if not getattr(current_user, "is_admin", False):
            return jsonify({"error": "Forbidden: administrator privileges required."}), 403
        if not getattr(current_user, "is_active", True):
            return jsonify({"error": "Administrator account is disabled."}), 403
        return fn(*args, **kwargs)
    return wrapper
