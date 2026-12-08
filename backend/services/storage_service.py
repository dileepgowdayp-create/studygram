"""
Local file storage service for uploaded videos and profile avatars.

Keeps media files safely under uploads/ with sanitized unique filenames
and stores only relative paths inside MySQL.
"""

import os
import uuid
from werkzeug.utils import secure_filename
from backend.utils.validators import allowed_file


def save_uploaded_file(file_storage, target_dir: str, upload_root: str, allowed_extensions: set[str]) -> tuple[str, int, str]:
    """Validate and store an uploaded file, returning (relative_path, size_bytes, mime_type)."""
    if not file_storage or not file_storage.filename:
        raise ValueError("No file was provided.")

    original_name = secure_filename(file_storage.filename)
    if not allowed_file(original_name, allowed_extensions):
        allowed_str = ", ".join(sorted(allowed_extensions))
        raise ValueError(f"Unsupported file type. Allowed formats: {allowed_str}.")

    os.makedirs(target_dir, exist_ok=True)
    ext = original_name.rsplit(".", 1)[1].lower()
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    abs_path = os.path.abspath(os.path.join(target_dir, unique_name))

    file_storage.save(abs_path)
    size_bytes = os.path.getsize(abs_path)
    rel_path = os.path.relpath(abs_path, os.path.abspath(upload_root)).replace("\\", "/")
    mime_type = file_storage.mimetype or (f"video/{ext}" if ext in {"mp4", "webm"} else f"image/{ext}")
    return rel_path, size_bytes, mime_type


def resolve_safe_upload_path(upload_root: str, relative_path: str) -> str | None:
    """Resolve a stored relative upload path while blocking directory traversal."""
    if not relative_path:
        return None
    root_abs = os.path.abspath(upload_root)
    candidate = os.path.abspath(os.path.join(root_abs, relative_path))
    if not candidate.startswith(root_abs + os.sep):
        return None
    return candidate


def delete_stored_file(upload_root: str, relative_path: str) -> None:
    """Delete a stored upload file if it exists safely under upload_root."""
    path = resolve_safe_upload_path(upload_root, relative_path)
    if path and os.path.isfile(path):
        os.remove(path)
