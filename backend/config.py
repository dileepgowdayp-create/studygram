"""
Configuration module for StudyGram.

Loads settings from environment variables (or a local .env file) so that
database credentials, secret keys, and AI thresholds are never hardcoded.
"""

import os
from urllib.parse import quote_plus
from dotenv import load_dotenv

# Resolve project root directory (one level above backend/)
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

# Load variables from .env at project root if present
load_dotenv(os.path.join(BASE_DIR, ".env"))


class Config:
    """Base application configuration."""

    # Flask session and CSRF secret key
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-before-running")

    # Cookie security settings (HTTPOnly prevents JS access to session cookies)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.environ.get("SESSION_COOKIE_SECURE", "0") == "1"

    # MySQL connection parameters
    DB_HOST = os.environ.get("DB_HOST", "localhost")
    DB_PORT = os.environ.get("DB_PORT", "3306")
    DB_USER = os.environ.get("DB_USER", "root")
    DB_PASSWORD = os.environ.get("DB_PASSWORD", "")
    DB_NAME = os.environ.get("DB_NAME", "studygram_db")

    # Encode password safely in case it contains '@', ':', '/', etc.
    _encoded_password = quote_plus(DB_PASSWORD)
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        f"mysql+pymysql://{DB_USER}:{_encoded_password}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # Prevents "MySQL server has gone away" timeouts on cloud hosts like PythonAnywhere
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
        "pool_recycle": 280,
    }

    # Local media storage directories (kept separate from MySQL records)
    UPLOAD_ROOT = os.path.join(BASE_DIR, "uploads")
    VIDEO_UPLOAD_FOLDER = os.path.join(UPLOAD_ROOT, "videos")
    AVATAR_UPLOAD_FOLDER = os.path.join(UPLOAD_ROOT, "avatars")

    # Upload limits & allowed extensions
    MAX_CONTENT_LENGTH_MB = int(os.environ.get("MAX_CONTENT_LENGTH_MB", "50"))
    MAX_CONTENT_LENGTH = MAX_CONTENT_LENGTH_MB * 1024 * 1024
    ALLOWED_VIDEO_EXTENSIONS = {"mp4", "webm"}
    ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

    # AI classifier thresholds
    AI_APPROVE_THRESHOLD = float(os.environ.get("AI_APPROVE_THRESHOLD", "0.70"))
    AI_REJECT_THRESHOLD = float(os.environ.get("AI_REJECT_THRESHOLD", "0.35"))

    # Path to saved AI artifacts
    AI_MODEL_DIR = os.path.join(BASE_DIR, "ai", "saved_models")


class TestConfig(Config):
    """Configuration used during automated pytest runs."""

    TESTING = True
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
