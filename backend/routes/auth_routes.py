"""
Authentication Blueprint — Student registration, login, logout, session info, and CSRF.
"""

from flask import Blueprint, jsonify, request, session
from flask_login import current_user, login_user, logout_user
from werkzeug.security import check_password_hash

from backend.extensions import db, limiter
from backend.models import User, Notification
from backend.services.auth_service import register_student
from backend.utils.decorators import student_required

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.route("/csrf-token", methods=["GET"])
def get_csrf_token():
    """Return CSRF token and current session user (called by main.js on every page load)."""
    from flask_wtf.csrf import generate_csrf

    token = generate_csrf()
    response_body = {"csrf_token": token}

    if current_user.is_authenticated and not getattr(current_user, "is_admin", False):
        interests = [
            {"id": i.topic.id, "name": i.topic.name}
            for i in current_user.userinteres if hasattr(current_user, "userinteres")
        ] if False else []

        from backend.models import UserInterest
        raw_interests = UserInterest.query.filter_by(user_id=current_user.id).all()
        interests = [{"id": ui.topic.id, "name": ui.topic.name} for ui in raw_interests]

        unread = Notification.query.filter_by(user_id=current_user.id, is_read=False).count()

        from backend.models import Domain
        domain = db.session.get(Domain, current_user.domain_id)

        response_body["user"] = {
            "id": current_user.id,
            "full_name": current_user.full_name,
            "email": current_user.email,
            "college": current_user.college,
            "domain_id": current_user.domain_id,
            "domain_name": domain.name if domain else "",
            "year_of_study": current_user.year_of_study,
            "bio": current_user.bio or "",
            "avatar_url": f"/api/media/avatars/{current_user.avatar_path.split('/')[-1]}" if current_user.avatar_path else "/assets/default-avatar.svg",
            "interests": interests,
        }
        response_body["unread_notifications"] = unread

    return jsonify(response_body), 200


@auth_bp.route("/me", methods=["GET"])
def me():
    """Return full current session info (same as /csrf-token, used by JS on page load)."""
    return get_csrf_token()


@auth_bp.route("/register", methods=["POST"])
@limiter.limit("10 per hour")
def register():
    """Register a new student account."""
    avatar_file = request.files.get("avatar")

    try:
        from flask import current_app
        user = register_student(
            form_data=request.form,
            avatar_file=avatar_file,
            app_config=current_app.config,
        )
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    login_user(user, remember=False)
    return jsonify({"message": "Registration successful.", "user_id": user.id}), 201


@auth_bp.route("/login", methods=["POST"])
@limiter.limit("20 per hour")
def login():
    """Authenticate a student by email and password."""
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({"error": "Email and password are required."}), 400

    user = User.query.filter_by(email=email).first()
    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({"error": "Invalid email address or password."}), 401

    if not user.is_active:
        return jsonify({"error": "Your account has been disabled. Please contact support."}), 403

    login_user(user, remember=False)
    return jsonify({"message": "Login successful.", "user_id": user.id}), 200


@auth_bp.route("/logout", methods=["POST"])
def logout():
    """Clear the student session."""
    logout_user()
    session.clear()
    return jsonify({"message": "Logged out successfully."}), 200
