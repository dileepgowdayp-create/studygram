"""
Content Moderation, User Reports, and Notification ORM models.
"""

from backend.extensions import db
from backend.models.user import utc_now


class Report(db.Model):
    __tablename__ = "reports"

    id = db.Column(db.Integer, primary_key=True)
    video_id = db.Column(db.Integer, db.ForeignKey("videos.id", ondelete="CASCADE"), nullable=False, index=True)
    reporter_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    reason = db.Column(db.String(300), nullable=False)
    status = db.Column(db.String(30), nullable=False, default="OPEN", index=True)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)
    updated_at = db.Column(db.DateTime, default=utc_now, onupdate=utc_now, nullable=False)

    video = db.relationship("Video")
    reporter = db.relationship("User")


class Notification(db.Model):
    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    message = db.Column(db.String(300), nullable=False)
    notification_type = db.Column(db.String(50), nullable=False, default="INFO")
    related_video_id = db.Column(db.Integer, db.ForeignKey("videos.id", ondelete="SET NULL"), nullable=True)
    is_read = db.Column(db.Boolean, default=False, nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)


class ModerationLog(db.Model):
    __tablename__ = "moderation_logs"

    id = db.Column(db.Integer, primary_key=True)
    video_id = db.Column(db.Integer, db.ForeignKey("videos.id", ondelete="CASCADE"), nullable=False, index=True)
    admin_id = db.Column(db.Integer, db.ForeignKey("admin_users.id", ondelete="SET NULL"), nullable=True)
    source = db.Column(db.String(20), nullable=False)  # AI or ADMIN
    decision = db.Column(db.String(30), nullable=False)  # APPROVED, PENDING_REVIEW, REJECTED
    confidence_score = db.Column(db.Float, nullable=True)
    note = db.Column(db.String(300), nullable=True)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)
