"""
StudyGram Flask Application Factory.

Creates, configures, and wires up the full Flask application:
  - SQLAlchemy ORM (MySQL via PyMySQL)
  - Flask-Login (student + admin session management)
  - Flask-WTF CSRF protection
  - Flask-Limiter (rate limiting)
  - Flask-CORS (cross-origin headers when needed)
  - All API Blueprints
  - Static frontend serving
  - Local media file serving (uploaded videos & avatars)
"""

import os
from flask import Flask, jsonify, send_from_directory
from backend.config import Config, BASE_DIR


def create_app(config_class=Config):
    frontend_dir = os.path.join(BASE_DIR, "frontend")

    app = Flask(
        __name__,
        static_folder=frontend_dir,
        static_url_path="",
    )
    app.config.from_object(config_class)

    # ── Create upload directories if they don't exist ──────────────────────
    os.makedirs(app.config["VIDEO_UPLOAD_FOLDER"], exist_ok=True)
    os.makedirs(app.config["AVATAR_UPLOAD_FOLDER"], exist_ok=True)

    # ── Initialize Flask extensions ─────────────────────────────────────────
    from backend.extensions import db, login_manager, csrf, cors, limiter
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    cors.init_app(app, supports_credentials=True)
    limiter.init_app(app)

    # ── Flask-Login: load user from session ID prefix (student: / admin:) ───
    @login_manager.user_loader
    def load_user(user_id_str: str):
        """Resolve 'student:<id>' and 'admin:<id>' session tokens."""
        from backend.models import User, AdminUser
        try:
            prefix, raw_id = user_id_str.split(":", 1)
            uid = int(raw_id)
            if prefix == "student":
                return db.session.get(User, uid)
            if prefix == "admin":
                return db.session.get(AdminUser, uid)
        except Exception:
            return None

    @login_manager.unauthorized_handler
    def unauthorized():
        return jsonify({"error": "Authentication required. Please log in."}), 401

    # ── Register all API Blueprints ─────────────────────────────────────────
    from backend.routes.auth_routes import auth_bp
    from backend.routes.admin_auth_routes import admin_auth_bp
    from backend.routes.video_routes import video_bp
    from backend.routes.interaction_routes import interaction_bp
    from backend.routes.search_routes import search_bp
    from backend.routes.community_routes import community_bp
    from backend.routes.user_routes import user_bp
    from backend.routes.recommendation_routes import recommendation_bp
    from backend.routes.admin_routes import admin_bp

    for blueprint in [
        auth_bp,
        admin_auth_bp,
        video_bp,
        interaction_bp,
        search_bp,
        community_bp,
        user_bp,
        recommendation_bp,
        admin_bp,
    ]:
        app.register_blueprint(blueprint)

    # ── Serve uploaded media files (videos and avatars) ─────────────────────
    @app.route("/api/media/videos/<path:filename>")
    def serve_video_file(filename):
        return send_from_directory(app.config["VIDEO_UPLOAD_FOLDER"], filename, conditional=True)

    @app.route("/api/media/avatars/<path:filename>")
    def serve_avatar_file(filename):
        return send_from_directory(app.config["AVATAR_UPLOAD_FOLDER"], filename)

    # ── Health check ────────────────────────────────────────────────────────
    @app.route("/api/health")
    def health_check():
        return jsonify({"status": "ok", "app": "StudyGram", "phase": "3-backend-wired"}), 200

    # ── Serve frontend pages ────────────────────────────────────────────────
    @app.route("/")
    def index():
        index_path = os.path.join(frontend_dir, "index.html")
        if os.path.exists(index_path):
            return send_from_directory(frontend_dir, "index.html")
        return jsonify({"app": "StudyGram", "message": "Frontend not found."}), 200

    return app


if __name__ == "__main__":
    studygram_app = create_app()
    # host="0.0.0.0" allows other devices on the same Wi-Fi/hotspot to access the app
    studygram_app.run(host="0.0.0.0", port=5000, debug=True)
