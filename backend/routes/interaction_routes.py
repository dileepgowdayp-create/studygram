"""
Interactions Blueprint — Like, Comment, Save, Follow, Watch tracking, and Reports.
"""

from flask import Blueprint, jsonify, request
from flask_login import current_user

from backend.extensions import db
from backend.models import Comment, Follow, Like, Notification, Report, SavedVideo, Video, WatchHistory
from backend.services.notification_service import create_notification
from backend.utils.decorators import student_required

interaction_bp = Blueprint("interactions", __name__)


# ---------- Like / Unlike ----------

@interaction_bp.route("/api/videos/<int:video_id>/like", methods=["POST"])
@student_required
def toggle_like(video_id):
    video = db.get_or_404(Video, video_id)
    if video.status != "APPROVED":
        return jsonify({"error": "Cannot interact with unapproved content."}), 403

    existing = Like.query.filter_by(user_id=current_user.id, video_id=video_id).first()
    if existing:
        db.session.delete(existing)
        liked = False
    else:
        db.session.add(Like(user_id=current_user.id, video_id=video_id))
        liked = True
        if video.creator_id != current_user.id:
            create_notification(
                video.creator_id,
                f"{current_user.full_name} liked your video '{video.title}'.",
                "LIKE",
                video.id,
            )

    db.session.commit()
    return jsonify({"liked": liked, "like_count": video.likes.count()}), 200


# ---------- Comments ----------

@interaction_bp.route("/api/videos/<int:video_id>/comments", methods=["POST"])
@student_required
def add_comment(video_id):
    video = db.get_or_404(Video, video_id)
    if video.status != "APPROVED":
        return jsonify({"error": "Cannot comment on unapproved content."}), 403

    content = ((request.get_json(silent=True) or {}).get("content") or "").strip()[:500]
    if not content:
        return jsonify({"error": "Comment content cannot be empty."}), 400

    comment = Comment(user_id=current_user.id, video_id=video_id, content=content)
    db.session.add(comment)

    if video.creator_id != current_user.id:
        create_notification(
            video.creator_id,
            f"{current_user.full_name} commented on your video '{video.title}'.",
            "COMMENT",
            video.id,
        )

    db.session.commit()
    return jsonify({"message": "Comment posted.", "comment_id": comment.id}), 201


@interaction_bp.route("/api/comments/<int:comment_id>", methods=["DELETE"])
@student_required
def delete_comment(comment_id):
    comment = db.get_or_404(Comment, comment_id)
    if comment.user_id != current_user.id:
        return jsonify({"error": "You can only delete your own comments."}), 403

    comment.is_deleted = True
    db.session.commit()
    return jsonify({"message": "Comment deleted."}), 200


# ---------- Save / Unsave ----------

@interaction_bp.route("/api/videos/<int:video_id>/save", methods=["POST"])
@student_required
def toggle_save(video_id):
    db.get_or_404(Video, video_id)
    existing = SavedVideo.query.filter_by(user_id=current_user.id, video_id=video_id).first()
    if existing:
        db.session.delete(existing)
        saved = False
    else:
        db.session.add(SavedVideo(user_id=current_user.id, video_id=video_id))
        saved = True

    db.session.commit()
    return jsonify({"saved": saved}), 200


# ---------- Follow / Unfollow Creator ----------

@interaction_bp.route("/api/users/<int:target_id>/follow", methods=["POST"])
@student_required
def toggle_follow(target_id):
    from backend.models import User
    target = db.get_or_404(User, target_id)
    if target.id == current_user.id:
        return jsonify({"error": "You cannot follow yourself."}), 400

    existing = Follow.query.filter_by(follower_id=current_user.id, followed_id=target_id).first()
    if existing:
        db.session.delete(existing)
        following = False
    else:
        db.session.add(Follow(follower_id=current_user.id, followed_id=target_id))
        following = True
        create_notification(
            target_id,
            f"{current_user.full_name} started following you.",
            "FOLLOW",
        )

    db.session.commit()
    return jsonify({"following": following}), 200


# ---------- Watch Duration Tracking ----------

@interaction_bp.route("/api/videos/<int:video_id>/watch", methods=["POST"])
@student_required
def track_watch(video_id):
    db.get_or_404(Video, video_id)
    seconds = int((request.get_json(silent=True) or {}).get("watch_duration_seconds", 0))
    seconds = max(0, min(seconds, 7200))  # Cap at 2 hours

    record = WatchHistory.query.filter_by(user_id=current_user.id, video_id=video_id).first()
    if record:
        record.watch_duration_seconds += seconds
    else:
        db.session.add(WatchHistory(user_id=current_user.id, video_id=video_id, watch_duration_seconds=seconds))

    db.session.commit()
    return jsonify({"message": "Watch duration recorded."}), 200


# ---------- Report Content ----------

@interaction_bp.route("/api/videos/<int:video_id>/report", methods=["POST"])
@student_required
def report_video(video_id):
    video = db.get_or_404(Video, video_id)
    reason = ((request.get_json(silent=True) or {}).get("reason") or "").strip()[:300]
    if not reason:
        return jsonify({"error": "Please provide a reason for reporting this video."}), 400

    # Prevent duplicate open reports from same user on same video
    existing = Report.query.filter_by(video_id=video_id, reporter_id=current_user.id, status="OPEN").first()
    if existing:
        return jsonify({"message": "You have already reported this video. Administrators will review it."}), 200

    db.session.add(Report(video_id=video_id, reporter_id=current_user.id, reason=reason, status="OPEN"))
    db.session.commit()
    return jsonify({"message": "Report submitted for administrator review."}), 201
