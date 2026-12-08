"""
Shared serializer helpers for Video and User API payloads.
"""

from backend.models import Follow, Like, SavedVideo


def avatar_public_url(avatar_path: str | None) -> str:
    """Convert stored avatar relative path into a public API URL or default icon."""
    if not avatar_path:
        return "/assets/default-avatar.svg"
    filename = avatar_path.split("/")[-1]
    return f"/api/media/avatars/{filename}"


def serialize_video(video, viewer=None) -> dict:
    """Convert a Video ORM object into a consistent JSON-friendly dictionary."""
    viewer_is_student = bool(viewer and getattr(viewer, "is_authenticated", False) and not getattr(viewer, "is_admin", False))

    is_liked = False
    is_saved = False
    is_following_creator = False

    if viewer_is_student:
        is_liked = Like.query.filter_by(user_id=viewer.id, video_id=video.id).first() is not None
        is_saved = SavedVideo.query.filter_by(user_id=viewer.id, video_id=video.id).first() is not None
        if viewer.id != video.creator_id:
            is_following_creator = (
                Follow.query.filter_by(follower_id=viewer.id, followed_id=video.creator_id).first()
                is not None
            )

    creator = video.creator
    active_comment_count = video.comments.filter_by(is_deleted=False).count()

    return {
        "id": video.id,
        "creator_id": video.creator_id,
        "creator_name": creator.full_name if creator else "Student",
        "creator_college": creator.college if creator else "",
        "creator_avatar": avatar_public_url(creator.avatar_path if creator else None),
        "title": video.title,
        "description": video.description,
        "subject_category": video.subject_category,
        "topic_id": video.topic_id,
        "community_id": video.community_id,
        "hashtags": video.hashtags,
        "transcript": video.transcript or "",
        "video_url": f"/api/videos/{video.id}/stream",
        "mime_type": video.mime_type,
        "file_size_bytes": video.file_size_bytes,
        "status": video.status,
        "ai_prediction": video.ai_prediction,
        "ai_confidence_score": video.ai_confidence_score,
        "like_count": video.likes.count(),
        "comment_count": active_comment_count,
        "is_liked": is_liked,
        "is_saved": is_saved,
        "is_following_creator": is_following_creator,
        "created_at": video.created_at.isoformat() if video.created_at else None,
    }
