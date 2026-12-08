"""
Server-side input and file validation helpers.
"""

import re

EMAIL_REGEX = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def is_valid_email(email: str) -> bool:
    """Validate basic email address structure."""
    return bool(email and EMAIL_REGEX.match(email.strip()))


def validate_password(password: str, confirm_password: str | None = None) -> str | None:
    """Return an error message if password is invalid, otherwise None."""
    if not password or len(password) < 6:
        return "Password must be at least 6 characters long."
    if len(password) > 128:
        return "Password is too long."
    if confirm_password is not None and password != confirm_password:
        return "Password and confirmation password do not match."
    return None


def allowed_file(filename: str, allowed_extensions: set[str]) -> bool:
    """Check whether filename has an allowed extension."""
    if not filename or "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in allowed_extensions


def clean_hashtags(raw_hashtags: str) -> str:
    """Normalize whitespace/comma-separated hashtags into clean '#tag' tokens."""
    if not raw_hashtags:
        return ""
    tokens = re.split(r"[\s,]+", raw_hashtags.strip())
    cleaned = []
    for tok in tokens:
        tok = tok.strip()
        if not tok:
            continue
        cleaned.append(tok if tok.startswith("#") else f"#{tok}")
    return " ".join(cleaned[:15])
