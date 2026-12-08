"""
Admin Authentication Blueprint — Separate admin login/logout from student sessions.
"""

from flask import Blueprint, jsonify, request, session
from flask_login import current_user, login_user, logout_user
from werkzeug.security import check_password_hash

from backend.extensions import limiter
from backend.models import AdminUser
from backend.utils.decorators import admin_required

admin_auth_bp = Blueprint("admin_auth", __name__, url_prefix="/api/admin/auth")


@admin_auth_bp.route("/login", methods=["POST"])
@limiter.limit("10 per hour")
def admin_login():
    """Authenticate an administrator account."""
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({"error": "Email and password are required."}), 400

    admin = AdminUser.query.filter_by(email=email, is_active=True).first()
    if not admin or not check_password_hash(admin.password_hash, password):
        return jsonify({"error": "Invalid administrator credentials."}), 401

    logout_user()          # Clear any active student session first
    session.clear()
    login_user(admin, remember=False)
    return jsonify({"message": "Administrator login successful.", "admin_id": admin.id}), 200


@admin_auth_bp.route("/logout", methods=["POST"])
@admin_required
def admin_logout():
    """Clear the administrator session."""
    logout_user()
    session.clear()
    return jsonify({"message": "Administrator logged out."}), 200
