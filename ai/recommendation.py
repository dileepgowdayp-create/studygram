"""
Personalized Video Recommendation Engine for StudyGram.

Scores approved videos based on user interests, followed topics,
followed creators, search history, watch time, likes, and saves.
"""

import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


def score_videos_for_user(user_id: int, candidate_videos: list) -> list:
    """
    Rank candidate approved videos by relevance to a specific user.

    Returns a list of (video, score) tuples sorted by descending score.
    """
    from backend.extensions import db
    from backend.models import (
        Follow, Like, SavedVideo, SearchHistory,
        TopicFollow, UserInterest, WatchHistory,
    )

    # ── Build user interest profile ──────────────────────────────────────
    # 1. Topic names from selected interests
    interest_topics = set()
    for ui in UserInterest.query.filter_by(user_id=user_id).all():
        if ui.topic:
            interest_topics.add(ui.topic.name.lower())

    # 2. Topic names from followed topics
    for tf in TopicFollow.query.filter_by(user_id=user_id).all():
        if tf.topic:
            interest_topics.add(tf.topic.name.lower())

    # 3. Creator IDs the user follows
    followed_creator_ids = set(
        f.followed_id for f in Follow.query.filter_by(follower_id=user_id).all()
    )

    # 4. Video IDs the user has liked
    liked_video_ids = set(
        l.video_id for l in Like.query.filter_by(user_id=user_id).all()
    )

    # 5. Video IDs the user has saved
    saved_video_ids = set(
        s.video_id for s in SavedVideo.query.filter_by(user_id=user_id).all()
    )

    # 6. Watch history (video_id -> total seconds watched)
    watch_map = {}
    for w in WatchHistory.query.filter_by(user_id=user_id).all():
        watch_map[w.video_id] = w.watch_duration_seconds

    # 7. Recent search keywords
    recent_searches = [
        sh.query_text.lower()
        for sh in (
            SearchHistory.query
            .filter_by(user_id=user_id)
            .order_by(SearchHistory.created_at.desc())
            .limit(15)
            .all()
        )
    ]

    # ── Score each candidate video ───────────────────────────────────────
    scored = []
    now = datetime.now(timezone.utc).replace(tzinfo=None)

    for video in candidate_videos:
        score = 0.0
        video_text = f"{video.title} {video.description} {video.hashtags} {video.subject_category}".lower()

        # Interest & topic matching (strongest signal)
        for topic in interest_topics:
            if topic in video_text:
                score += 4.0

        # Search history matching
        for query in recent_searches:
            if query in video_text:
                score += 2.5

        # Followed creator boost
        if video.creator_id in followed_creator_ids:
            score += 5.0

        # Penalize already-consumed content (avoid showing same videos again)
        if video.id in liked_video_ids:
            score -= 1.5
        if video.id in saved_video_ids:
            score -= 1.0
        if video.id in watch_map and watch_map[video.id] > 30:
            score -= 2.0  # Already watched significantly

        # Like count popularity boost (mild)
        like_count = video.likes.count() if hasattr(video, 'likes') else 0
        score += min(like_count * 0.3, 3.0)  # Cap at 3 points

        # Recency boost (newer videos get a slight advantage)
        if video.created_at:
            age_days = max(0, (now - video.created_at).days)
            score += max(0, 7 - age_days * 0.2)  # Up to 7 points for very new content

        scored.append((video, round(score, 2)))

    # Sort by score descending, then by creation date as tiebreaker
    scored.sort(key=lambda x: (x[1], x[0].created_at or now), reverse=True)
    return scored
