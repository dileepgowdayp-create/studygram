"""
Recommendation Blueprint — Personalized approved video ranking for the Feed.
Falls back to popular/recent approved videos for cold-start (new) users.
"""

from flask import Blueprint, jsonify
from flask_login import current_user

from backend.extensions import db
from backend.models import Like, SavedVideo, SearchHistory, TopicFollow, UserInterest, Video, WatchHistory, Follow
from backend.services.video_serializer import serialize_video

recommendation_bp = Blueprint("recommendations", __name__, url_prefix="/api/recommendations")


@recommendation_bp.route("", methods=["GET"])
def get_recommendations():
    """Return a ranked list of approved educational videos personalized to the viewer."""

    if not current_user.is_authenticated or getattr(current_user, "is_admin", False):
        # Cold start: return most recent approved videos
        videos = Video.query.filter_by(status="APPROVED").order_by(Video.created_at.desc()).limit(15).all()
        return jsonify({"videos": [serialize_video(v, current_user) for v in videos]}), 200

    try:
        from ai.recommendation import score_videos_for_user
        videos = Video.query.filter_by(status="APPROVED").order_by(Video.created_at.desc()).limit(100).all()
        scored = score_videos_for_user(current_user.id, videos)
        return jsonify({"videos": [serialize_video(v, current_user) for v, _ in scored[:15]]}), 200
    except (ImportError, Exception):
        pass

    # Fallback: interest-based keyword matching without ML model
    interest_topics = [ui.topic for ui in UserInterest.query.filter_by(user_id=current_user.id).all()]
    followed_topics = [tf.topic for tf in TopicFollow.query.filter_by(user_id=current_user.id).all()]
    all_topic_names = {t.name.lower() for t in interest_topics + followed_topics}

    followed_creator_ids = [f.followed_id for f in Follow.query.filter_by(follower_id=current_user.id).all()]

    liked_video_ids = {l.video_id for l in Like.query.filter_by(user_id=current_user.id).all()}
    saved_video_ids = {s.video_id for s in SavedVideo.query.filter_by(user_id=current_user.id).all()}
    watched_video_ids = {w.video_id for w in WatchHistory.query.filter_by(user_id=current_user.id).all()}

    recent_searches = [
        sh.query_text.lower()
        for sh in SearchHistory.query.filter_by(user_id=current_user.id).order_by(SearchHistory.created_at.desc()).limit(10).all()
    ]

    all_videos = Video.query.filter_by(status="APPROVED").order_by(Video.created_at.desc()).limit(80).all()

    def relevance_score(v):
        score = 0.0
        text = f"{v.title} {v.description} {v.hashtags} {v.subject_category}".lower()

        for topic in all_topic_names:
            if topic in text:
                score += 3.0

        for q in recent_searches:
            if q in text:
                score += 2.0

        if v.creator_id in followed_creator_ids:
            score += 4.0
        if v.id in liked_video_ids:
            score -= 1.0
        if v.id in saved_video_ids:
            score -= 1.0
        if v.id in watched_video_ids:
            score -= 0.5

        # Slight recency boost
        if v.created_at:
            from datetime import datetime, timezone
            age_days = (datetime.now(timezone.utc).replace(tzinfo=None) - v.created_at).days
            score += max(0, 5 - age_days * 0.1)

        return score

    ranked = sorted(all_videos, key=relevance_score, reverse=True)
    return jsonify({"videos": [serialize_video(v, current_user) for v in ranked[:15]]}), 200
