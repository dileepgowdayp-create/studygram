"""
Video, Interaction, Watch History, and Search History ORM models.
"""

from backend.extensions import db
from backend.models.user import utc_now


class Video(db.Model):
    __tablename__ = "videos"

    id = db.Column(db.Integer, primary_key=True)
    creator_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = db.Column(db.String(160), nullable=False, index=True)
    description = db.Column(db.Text, nullable=False)
    subject_category = db.Column(db.String(120), nullable=False, index=True)
    topic_id = db.Column(db.Integer, db.ForeignKey("topics.id", ondelete="SET NULL"), nullable=True, index=True)
    community_id = db.Column(db.Integer, db.ForeignKey("communities.id", ondelete="SET NULL"), nullable=True, index=True)
    hashtags = db.Column(db.String(300), nullable=False, default="")
    transcript = db.Column(db.Text, nullable=True, default="")
    file_path = db.Column(db.String(255), nullable=False)
    mime_type = db.Column(db.String(80), nullable=False, default="video/mp4")
    file_size_bytes = db.Column(db.Integer, nullable=False, default=0)

    # Moderation & AI classification fields
    status = db.Column(db.String(30), nullable=False, default="PENDING_REVIEW", index=True)
    ai_prediction = db.Column(db.String(40), nullable=True)
    ai_confidence_score = db.Column(db.Float, nullable=True)

    created_at = db.Column(db.DateTime, default=utc_now, nullable=False, index=True)
    updated_at = db.Column(db.DateTime, default=utc_now, onupdate=utc_now, nullable=False)

    creator = db.relationship("User", backref=db.backref("videos", lazy="dynamic"))
    topic = db.relationship("Topic")
    community = db.relationship("Community")
    likes = db.relationship("Like", backref="video", cascade="all, delete-orphan", lazy="dynamic")
    comments = db.relationship("Comment", backref="video", cascade="all, delete-orphan", lazy="dynamic")
    saves = db.relationship("SavedVideo", backref="video", cascade="all, delete-orphan", lazy="dynamic")


class Like(db.Model):
    __tablename__ = "likes"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    video_id = db.Column(db.Integer, db.ForeignKey("videos.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)

    __table_args__ = (
        db.UniqueConstraint("user_id", "video_id", name="uq_user_video_like"),
    )


class Comment(db.Model):
    __tablename__ = "comments"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    video_id = db.Column(db.Integer, db.ForeignKey("videos.id", ondelete="CASCADE"), nullable=False, index=True)
    content = db.Column(db.String(500), nullable=False)
    is_deleted = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)
    updated_at = db.Column(db.DateTime, default=utc_now, onupdate=utc_now, nullable=False)

    author = db.relationship("User")


class SavedVideo(db.Model):
    __tablename__ = "saved_videos"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    video_id = db.Column(db.Integer, db.ForeignKey("videos.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)

    __table_args__ = (
        db.UniqueConstraint("user_id", "video_id", name="uq_user_saved_video"),
    )


class WatchHistory(db.Model):
    __tablename__ = "watch_history"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    video_id = db.Column(db.Integer, db.ForeignKey("videos.id", ondelete="CASCADE"), nullable=False, index=True)
    watch_duration_seconds = db.Column(db.Integer, default=0, nullable=False)
    last_watched_at = db.Column(db.DateTime, default=utc_now, onupdate=utc_now, nullable=False)

    __table_args__ = (
        db.UniqueConstraint("user_id", "video_id", name="uq_watch_history"),
    )


class SearchHistory(db.Model):
    __tablename__ = "search_history"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    query_text = db.Column(db.String(200), nullable=False)
    subject_filter = db.Column(db.String(120), nullable=True)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)
