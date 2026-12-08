"""
Video Upload, Feed, Streaming, Details, and Deletion Blueprint.
"""

import os
from flask import Blueprint, current_app, jsonify, request, send_file
from flask_login import current_user

from backend.extensions import db, limiter
from backend.models import Video
from backend.services.moderation_service import classify_uploaded_video
from backend.services.storage_service import (
    delete_stored_file,
    resolve_safe_upload_path,
    save_uploaded_file,
)
from backend.services.video_serializer import serialize_video
from backend.utils.decorators import student_required
from backend.utils.validators import clean_hashtags

video_bp = Blueprint("videos", __name__, url_prefix="/api/videos")

ALLOWED_STATUSES = {"APPROVED", "PENDING_REVIEW", "REJECTED"}


@video_bp.route("/upload", methods=["POST"])
@student_required
@limiter.limit("20 per day")
def upload_video():
    """Accept a video file + metadata, classify it via AI, and store it."""
    file = request.files.get("video_file")
    title = (request.form.get("title") or "").strip()[:160]
    description = (request.form.get("description") or "").strip()
    subject_category = (request.form.get("subject_category") or "").strip()[:120]
    hashtags_raw = (request.form.get("hashtags") or "").strip()
    transcript = (request.form.get("transcript") or "").strip()

    if not all([file, title, description, subject_category, hashtags_raw]):
        return jsonify({"error": "Title, description, subject category, hashtags, and video file are all required."}), 400

    if file.content_length and file.content_length > current_app.config["MAX_CONTENT_LENGTH"]:
        return jsonify({"error": f"File exceeds the {current_app.config['MAX_CONTENT_LENGTH_MB']} MB limit."}), 413

    try:
        rel_path, size_bytes, mime_type = save_uploaded_file(
            file,
            current_app.config["VIDEO_UPLOAD_FOLDER"],
            current_app.config["UPLOAD_ROOT"],
            current_app.config["ALLOWED_VIDEO_EXTENSIONS"],
        )
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    hashtags = clean_hashtags(hashtags_raw)
    video = Video(
        creator_id=current_user.id,
        title=title,
        description=description,
        subject_category=subject_category,
        hashtags=hashtags,
        transcript=transcript[:5000] if transcript else "",
        file_path=rel_path,
        file_size_bytes=size_bytes,
        mime_type=mime_type,
        status="PENDING_REVIEW",
    )
    db.session.add(video)
    db.session.flush()  # get video.id before classification writes logs

    classify_uploaded_video(video, current_app.config)
    db.session.commit()

    return jsonify({"message": "Upload successful.", "video": serialize_video(video, current_user)}), 201


@video_bp.route("", methods=["GET"])
def list_videos():
    """Return approved videos for the feed. mode=following or latest."""
    mode = request.args.get("mode", "latest")
    page = max(1, request.args.get("page", 1, type=int))
    per_page = 12

    query = Video.query.filter_by(status="APPROVED")

    if mode == "following" and current_user.is_authenticated and not getattr(current_user, "is_admin", False):
        from backend.models import Follow
        followed_ids = [f.followed_id for f in Follow.query.filter_by(follower_id=current_user.id).all()]
        if followed_ids:
            query = query.filter(Video.creator_id.in_(followed_ids))
        else:
            query = query.filter(False)  # No follows yet — empty result

    query = query.order_by(Video.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    videos = [serialize_video(v, current_user) for v in pagination.items]
    return jsonify({"videos": videos, "total": pagination.total, "page": page, "pages": pagination.pages}), 200


@video_bp.route("/<int:video_id>", methods=["GET"])
def get_video(video_id):
    """Return full details of a single video plus its comments."""
    video = db.get_or_404(Video, video_id)

    # Guests only see APPROVED videos; owners see their own regardless
    if video.status != "APPROVED":
        is_owner = current_user.is_authenticated and not getattr(current_user, "is_admin", False) and current_user.id == video.creator_id
        is_admin = current_user.is_authenticated and getattr(current_user, "is_admin", False)
        if not is_owner and not is_admin:
            return jsonify({"error": "Video not found or not yet approved."}), 404

    from backend.models import Comment
    comments = Comment.query.filter_by(video_id=video_id, is_deleted=False).order_by(Comment.created_at.asc()).all()
    comments_data = [
        {
            "id": c.id,
            "user_id": c.user_id,
            "author_name": c.author.full_name if c.author else "Student",
            "content": c.content,
            "created_at": c.created_at.isoformat() if c.created_at else None,
        }
        for c in comments
    ]

    return jsonify({"video": serialize_video(video, current_user), "comments": comments_data}), 200


@video_bp.route("/<int:video_id>/stream", methods=["GET"])
def stream_video(video_id):
    """Stream video file with HTTP Range support (allows browser seeking)."""
    video = db.get_or_404(Video, video_id)

    if video.status != "APPROVED":
        is_owner = current_user.is_authenticated and not getattr(current_user, "is_admin", False) and current_user.id == video.creator_id
        is_admin = current_user.is_authenticated and getattr(current_user, "is_admin", False)
        if not is_owner and not is_admin:
            return jsonify({"error": "Video not available."}), 404

    abs_path = resolve_safe_upload_path(current_app.config["UPLOAD_ROOT"], video.file_path)
    if not abs_path or not os.path.isfile(abs_path):
        return jsonify({"error": "Video file not found on server."}), 404

    return send_file(abs_path, mimetype=video.mime_type, conditional=True)


@video_bp.route("/<int:video_id>", methods=["DELETE"])
@student_required
def delete_video(video_id):
    """Allow a student to delete their own video."""
    video = db.get_or_404(Video, video_id)
    if video.creator_id != current_user.id:
        return jsonify({"error": "You can only delete your own videos."}), 403

    delete_stored_file(current_app.config["UPLOAD_ROOT"], video.file_path)
    db.session.delete(video)
    db.session.commit()
    return jsonify({"message": "Video deleted successfully."}), 200
