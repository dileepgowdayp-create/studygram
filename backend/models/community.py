"""
Learning Community and Membership ORM models.
"""

from backend.extensions import db
from backend.models.user import utc_now


class Community(db.Model):
    __tablename__ = "communities"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(140), unique=True, nullable=False, index=True)
    description = db.Column(db.String(300), nullable=True)
    domain_id = db.Column(db.Integer, db.ForeignKey("domains.id", ondelete="CASCADE"), nullable=False, index=True)
    is_branch_default = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)
    updated_at = db.Column(db.DateTime, default=utc_now, onupdate=utc_now, nullable=False)

    memberships = db.relationship("CommunityMember", backref="community", cascade="all, delete-orphan", lazy="dynamic")


class CommunityMember(db.Model):
    __tablename__ = "community_members"

    id = db.Column(db.Integer, primary_key=True)
    community_id = db.Column(db.Integer, db.ForeignKey("communities.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    joined_at = db.Column(db.DateTime, default=utc_now, nullable=False)

    user = db.relationship("User")

    __table_args__ = (
        db.UniqueConstraint("community_id", "user_id", name="uq_community_member"),
    )
