"""
Search & Topic Blueprint — Keyword search across videos, topic listing, topic follow toggle.
"""

from flask import Blueprint, jsonify, request
from flask_login import current_user
from sqlalchemy import or_

from backend.extensions import db
from backend.models import SearchHistory, Topic, TopicFollow, Video
from backend.services.video_serializer import serialize_video
from backend.utils.decorators import student_required

search_bp = Blueprint("search", __name__)


@search_bp.route("/api/search", methods=["GET"])
def search_videos():
    """Search approved videos by keyword and/or subject category."""
    query_text = (request.args.get("q") or "").strip()[:200]
    subject_filter = (request.args.get("subject") or "").strip()
    page = max(1, request.args.get("page", 1, type=int))
    per_page = 15

    video_query = Video.query.filter_by(status="APPROVED")

    if query_text:
        like_expr = f"%{query_text}%"
        video_query = video_query.filter(
            or_(
                Video.title.ilike(like_expr),
                Video.description.ilike(like_expr),
                Video.hashtags.ilike(like_expr),
                Video.subject_category.ilike(like_expr),
            )
        )

    if subject_filter:
        video_query = video_query.filter(Video.subject_category.ilike(f"%{subject_filter}%"))

    video_query = video_query.order_by(Video.created_at.desc())
    pagination = video_query.paginate(page=page, per_page=per_page, error_out=False)

    # Log search history for authenticated students (powers recommendation engine)
    if current_user.is_authenticated and not getattr(current_user, "is_admin", False) and query_text:
        db.session.add(SearchHistory(
            user_id=current_user.id,
            query_text=query_text,
            subject_filter=subject_filter or None,
        ))
        db.session.commit()

    videos = [serialize_video(v, current_user) for v in pagination.items]
    return jsonify({"videos": videos, "total": pagination.total, "page": page, "pages": pagination.pages}), 200


@search_bp.route("/api/topics", methods=["GET"])
def list_topics():
    """Return all subject topics. Marks followed status for logged-in students."""
    topics = Topic.query.order_by(Topic.name).all()
    viewer_is_student = (
        current_user.is_authenticated and not getattr(current_user, "is_admin", False)
    )

    followed_ids = set()
    if viewer_is_student:
        followed_ids = {
            tf.topic_id for tf in TopicFollow.query.filter_by(user_id=current_user.id).all()
        }

    result = [
        {
            "id": t.id,
            "name": t.name,
            "domain_id": t.domain_id,
            "is_followed": t.id in followed_ids,
        }
        for t in topics
    ]
    return jsonify({"topics": result}), 200


@search_bp.route("/api/topics/<int:topic_id>/follow", methods=["POST"])
@student_required
def toggle_topic_follow(topic_id):
    """Follow or unfollow a learning topic for personalized recommendations."""
    db.get_or_404(Topic, topic_id)
    existing = TopicFollow.query.filter_by(user_id=current_user.id, topic_id=topic_id).first()
    if existing:
        db.session.delete(existing)
        followed = False
    else:
        db.session.add(TopicFollow(user_id=current_user.id, topic_id=topic_id))
        followed = True

    db.session.commit()
    return jsonify({"followed": followed}), 200
