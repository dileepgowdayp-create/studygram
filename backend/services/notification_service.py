"""
Notification creation helper service.
"""

from backend.extensions import db
from backend.models import Notification


def create_notification(
    user_id: int,
    message: str,
    notification_type: str = "INFO",
    related_video_id: int | None = None,
) -> Notification:
    """Queue an unread notification for a student user (caller commits)."""
    notif = Notification(
        user_id=user_id,
        message=message[:300],
        notification_type=notification_type,
        related_video_id=related_video_id,
        is_read=False,
    )
    db.session.add(notif)
    return notif
