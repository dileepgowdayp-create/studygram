"""
User Profile and Notifications Blueprint.
"""

from flask import Blueprint, jsonify, request
from flask_login import current_user
from werkzeug.security import generate_password_hash

from backend.extensions import db
from backend.models import Domain, Follow, Notification, Topic, User, UserInterest, Video
from backend.services.video_serializer import serialize_video, avatar_public_url
from backend.utils.decorators import student_required

user_bp = Blueprint("users", __name__)


def _serialize_user(user, viewer=None) -> dict:
    domain = db.session.get(Domain, user.domain_id)
    viewer_is_student = (
        viewer and getattr(viewer, "is_authenticated", False) and not getattr(viewer, "is_admin", False)
    )
    is_following = False
    if viewer_is_student and viewer.id != user.id:
        is_following = Follow.query.filter_by(follower_id=viewer.id, followed_id=user.id).first() is not None

    interests = [
        {"id": ui.topic.id, "name": ui.topic.name}
        for ui in UserInterest.query.filter_by(user_id=user.id).all()
    ]

    return {
        "id": user.id,
        "full_name": user.full_name,
        "email": user.email if (viewer_is_student and viewer.id == user.id) else None,
        "college": user.college,
        "domain_id": user.domain_id,
        "domain_name": domain.name if domain else "",
        "year_of_study": user.year_of_study,
        "bio": user.bio or "",
        "avatar_url": avatar_public_url(user.avatar_path),
        "followers_count": Follow.query.filter_by(followed_id=user.id).count(),
        "following_count": Follow.query.filter_by(follower_id=user.id).count(),
        "interests": interests,
        "is_following": is_following,
        "is_active": user.is_active,
    }


@user_bp.route("/api/users/me", methods=["GET"])
@student_required
def get_my_profile():
    videos = Video.query.filter_by(creator_id=current_user.id).order_by(Video.created_at.desc()).all()
    serialized = []
    for v in videos:
        v.show_status = True
        serialized.append(serialize_video(v, current_user))

    return jsonify({"user": _serialize_user(current_user, current_user), "videos": serialized}), 200


@user_bp.route("/api/users/<int:user_id>", methods=["GET"])
def get_user_profile(user_id):
    user = db.get_or_404(User, user_id)
    # Public profiles show only APPROVED videos
    is_own_profile = (
        current_user.is_authenticated
        and not getattr(current_user, "is_admin", False)
        and current_user.id == user_id
    )
    if is_own_profile:
        videos = Video.query.filter_by(creator_id=user_id).order_by(Video.created_at.desc()).all()
    else:
        videos = Video.query.filter_by(creator_id=user_id, status="APPROVED").order_by(Video.created_at.desc()).all()

    return jsonify({"user": _serialize_user(user, current_user), "videos": [serialize_video(v, current_user) for v in videos]}), 200


@user_bp.route("/api/users/me", methods=["PUT"])
@student_required
def update_my_profile():
    data = request.get_json(silent=True) or {}
    full_name = (data.get("full_name") or "").strip()
    college = (data.get("college") or "").strip()
    year_of_study = (data.get("year_of_study") or "").strip()
    bio = (data.get("bio") or "").strip()[:250]
    topic_ids = data.get("topic_ids", [])

    if not full_name or not college or not year_of_study:
        return jsonify({"error": "Name, college and year are required."}), 400

    current_user.full_name = full_name
    current_user.college = college
    current_user.year_of_study = year_of_study
    current_user.bio = bio

    # Replace interests
    UserInterest.query.filter_by(user_id=current_user.id).delete()
    if topic_ids:
        valid_topics = Topic.query.filter(Topic.id.in_(topic_ids)).all()
        for t in valid_topics:
            db.session.add(UserInterest(user_id=current_user.id, topic_id=t.id))

    db.session.commit()
    return jsonify({"message": "Profile updated successfully."}), 200


@user_bp.route("/api/users/me/saved", methods=["GET"])
@student_required
def get_saved_videos():
    from backend.models import SavedVideo
    saved = SavedVideo.query.filter_by(user_id=current_user.id).order_by(SavedVideo.created_at.desc()).all()
    videos = []
    for s in saved:
        video = db.session.get(Video, s.video_id)
        if video and video.status == "APPROVED":
            videos.append(serialize_video(video, current_user))
    return jsonify({"videos": videos}), 200


# ---------- Notifications ----------

@user_bp.route("/api/notifications", methods=["GET"])
@student_required
def get_notifications():
    items = Notification.query.filter_by(user_id=current_user.id).order_by(Notification.created_at.desc()).limit(50).all()
    return jsonify({
        "notifications": [
            {
                "id": n.id,
                "message": n.message,
                "notification_type": n.notification_type,
                "related_video_id": n.related_video_id,
                "is_read": n.is_read,
                "created_at": n.created_at.isoformat() if n.created_at else None,
            }
            for n in items
        ]
    }), 200


@user_bp.route("/api/notifications/<int:notif_id>/read", methods=["POST"])
@student_required
def mark_notification_read(notif_id):
    notif = db.get_or_404(Notification, notif_id)
    if notif.user_id != current_user.id:
        return jsonify({"error": "Access denied."}), 403
    notif.is_read = True
    db.session.commit()
    return jsonify({"message": "Notification marked as read."}), 200


@user_bp.route("/api/notifications/read-all", methods=["POST"])
@student_required
def mark_all_notifications_read():
    Notification.query.filter_by(user_id=current_user.id, is_read=False).update({"is_read": True})
    db.session.commit()
    return jsonify({"message": "All notifications marked as read."}), 200
