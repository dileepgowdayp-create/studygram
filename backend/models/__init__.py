"""
Export all 18 SQLAlchemy ORM models so SQLAlchemy metadata discovers every table.
"""

from backend.models.user import (
    AdminUser,
    Domain,
    Follow,
    Topic,
    TopicFollow,
    User,
    UserInterest,
)
from backend.models.community import Community, CommunityMember
from backend.models.video import (
    Comment,
    Like,
    SavedVideo,
    SearchHistory,
    Video,
    WatchHistory,
)
from backend.models.moderation import ModerationLog, Notification, Report

__all__ = [
    "Domain",
    "Topic",
    "User",
    "UserInterest",
    "Follow",
    "TopicFollow",
    "AdminUser",
    "Community",
    "CommunityMember",
    "Video",
    "Like",
    "Comment",
    "SavedVideo",
    "WatchHistory",
    "SearchHistory",
    "Report",
    "Notification",
    "ModerationLog",
]
