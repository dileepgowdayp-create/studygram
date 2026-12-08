"""
Communities Blueprint — List communities, join/leave, view community posts and members.
Also exposes /api/communities/catalog for registration domain + topic dropdowns.
"""

from flask import Blueprint, jsonify, request
from flask_login import current_user

from backend.extensions import db
from backend.models import Community, CommunityMember, Domain, Topic, User, Video
from backend.services.video_serializer import serialize_video
from backend.utils.decorators import student_required

community_bp = Blueprint("communities", __name__, url_prefix="/api/communities")


@community_bp.route("", methods=["GET"])
def list_communities():
    """Return all communities with member count and viewer membership status."""
    communities = Community.query.order_by(Community.name).all()
    viewer_is_student = (
        current_user.is_authenticated and not getattr(current_user, "is_admin", False)
    )

    member_community_ids = set()
    if viewer_is_student:
        member_community_ids = {
            m.community_id
            for m in CommunityMember.query.filter_by(user_id=current_user.id).all()
        }

    result = []
    for c in communities:
        domain = db.session.get(Domain, c.domain_id)
        result.append({
            "id": c.id,
            "name": c.name,
            "description": c.description or "",
            "domain_id": c.domain_id,
            "domain_name": domain.name if domain else "",
            "is_branch_default": c.is_branch_default,
            "member_count": c.memberships.count(),
            "is_member": c.id in member_community_ids,
        })

    return jsonify({"communities": result}), 200


@community_bp.route("/catalog", methods=["GET"])
def catalog():
    """Return domains + topics for registration and admin forms."""
    domains = [{"id": d.id, "name": d.name} for d in Domain.query.order_by(Domain.name).all()]
    topics = [{"id": t.id, "name": t.name, "domain_id": t.domain_id} for t in Topic.query.order_by(Topic.name).all()]
    return jsonify({"domains": domains, "topics": topics}), 200


@community_bp.route("/<int:community_id>", methods=["GET"])
def get_community(community_id):
    """Return community details, its approved videos, and member list."""
    community = db.get_or_404(Community, community_id)
    domain = db.session.get(Domain, community.domain_id)

    videos = (
        Video.query
        .filter_by(community_id=community_id, status="APPROVED")
        .order_by(Video.created_at.desc())
        .limit(20)
        .all()
    )

    members_records = (
        CommunityMember.query
        .filter_by(community_id=community_id)
        .limit(50)
        .all()
    )
    members_data = []
    for m in members_records:
        u = db.session.get(User, m.user_id)
        if u and u.is_active:
            members_data.append({
                "id": u.id,
                "full_name": u.full_name,
                "college": u.college,
                "year_of_study": u.year_of_study,
                "avatar_url": f"/api/media/avatars/{u.avatar_path.split('/')[-1]}" if u.avatar_path else "/assets/default-avatar.svg",
            })

    return jsonify({
        "community": {
            "id": community.id,
            "name": community.name,
            "description": community.description or "",
            "domain_name": domain.name if domain else "",
            "is_branch_default": community.is_branch_default,
            "member_count": community.memberships.count(),
        },
        "videos": [serialize_video(v, current_user) for v in videos],
        "members": members_data,
    }), 200


@community_bp.route("/<int:community_id>/join", methods=["POST"])
@student_required
def join_community(community_id):
    db.get_or_404(Community, community_id)
    existing = CommunityMember.query.filter_by(community_id=community_id, user_id=current_user.id).first()
    if not existing:
        db.session.add(CommunityMember(community_id=community_id, user_id=current_user.id))
        db.session.commit()
    return jsonify({"message": "Joined community.", "joined": True}), 200


@community_bp.route("/<int:community_id>/leave", methods=["POST"])
@student_required
def leave_community(community_id):
    community = db.get_or_404(Community, community_id)
    if community.is_branch_default:
        return jsonify({"error": "You cannot leave your default branch community."}), 400

    existing = CommunityMember.query.filter_by(community_id=community_id, user_id=current_user.id).first()
    if existing:
        db.session.delete(existing)
        db.session.commit()
    return jsonify({"message": "Left community.", "joined": False}), 200
