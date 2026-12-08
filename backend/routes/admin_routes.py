"""
Admin Dashboard Blueprint — Stats, video moderation, user management, communities, reports.
All routes require an authenticated administrator session.
"""

from flask import Blueprint, jsonify, request

from backend.extensions import db
from backend.models import (
    AdminUser, Community, CommunityMember, Domain, ModerationLog, Report,
    Topic, User, Video, Comment,
)
from backend.services.moderation_service import apply_admin_decision
from backend.services.video_serializer import serialize_video
from backend.utils.decorators import admin_required

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


@admin_bp.route("/dashboard", methods=["GET"])
@admin_required
def dashboard():
    """Return platform-wide summary statistics."""
    stats = {
        "total_users": User.query.count(),
        "total_videos": Video.query.count(),
        "approved_videos": Video.query.filter_by(status="APPROVED").count(),
        "pending_videos": Video.query.filter_by(status="PENDING_REVIEW").count(),
        "rejected_videos": Video.query.filter_by(status="REJECTED").count(),
        "total_communities": Community.query.count(),
    }
    return jsonify({"stats": stats}), 200


@admin_bp.route("/pending-videos", methods=["GET"])
@admin_required
def pending_videos():
    """Return videos awaiting manual moderation review."""
    videos = Video.query.filter_by(status="PENDING_REVIEW").order_by(Video.created_at.asc()).all()
    result = []
    for v in videos:
        data = serialize_video(v)
        data["creator_name"] = v.creator.full_name if v.creator else "Unknown"
        result.append(data)
    return jsonify({"videos": result}), 200


@admin_bp.route("/videos", methods=["GET"])
@admin_required
def all_videos():
    """Return all uploaded videos for admin review."""
    status_filter = request.args.get("status")
    query = Video.query
    if status_filter and status_filter.upper() in {"APPROVED", "PENDING_REVIEW", "REJECTED"}:
        query = query.filter_by(status=status_filter.upper())
    videos = query.order_by(Video.created_at.desc()).limit(100).all()
    result = []
    for v in videos:
        data = serialize_video(v)
        data["creator_name"] = v.creator.full_name if v.creator else "Unknown"
        result.append(data)
    return jsonify({"videos": result}), 200


@admin_bp.route("/videos/<int:video_id>/approve", methods=["POST"])
@admin_required
def approve_video(video_id):
    video = db.get_or_404(Video, video_id)
    note = (request.get_json(silent=True) or {}).get("note", "")
    apply_admin_decision(video, db.session.get(AdminUser, _get_admin_id()), "APPROVED", note)
    return jsonify({"message": "Video approved and published.", "status": "APPROVED"}), 200


@admin_bp.route("/videos/<int:video_id>/reject", methods=["POST"])
@admin_required
def reject_video(video_id):
    video = db.get_or_404(Video, video_id)
    note = (request.get_json(silent=True) or {}).get("note", "")
    apply_admin_decision(video, db.session.get(AdminUser, _get_admin_id()), "REJECTED", note)
    return jsonify({"message": "Video rejected.", "status": "REJECTED"}), 200


@admin_bp.route("/reports", methods=["GET"])
@admin_required
def list_reports():
    reports = Report.query.filter_by(status="OPEN").order_by(Report.created_at.asc()).all()
    result = [
        {
            "id": r.id,
            "video_id": r.video_id,
            "video_title": r.video.title if r.video else "Deleted",
            "reporter_name": r.reporter.full_name if r.reporter else "Unknown",
            "reason": r.reason,
            "status": r.status,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        }
        for r in reports
    ]
    return jsonify({"reports": result}), 200


@admin_bp.route("/reports/<int:report_id>/resolve", methods=["POST"])
@admin_required
def resolve_report(report_id):
    report = db.get_or_404(Report, report_id)
    action = (request.get_json(silent=True) or {}).get("action", "dismiss")
    report.status = "RESOLVED"

    if action == "reject_video" and report.video:
        report.video.status = "REJECTED"

    db.session.commit()
    return jsonify({"message": "Report resolved."}), 200


@admin_bp.route("/users", methods=["GET"])
@admin_required
def list_users():
    users = User.query.order_by(User.created_at.desc()).all()
    result = []
    for u in users:
        domain = db.session.get(Domain, u.domain_id)
        result.append({
            "id": u.id,
            "full_name": u.full_name,
            "email": u.email,
            "college": u.college,
            "domain_name": domain.name if domain else "",
            "year_of_study": u.year_of_study,
            "is_active": u.is_active,
            "created_at": u.created_at.isoformat() if u.created_at else None,
        })
    return jsonify({"users": result}), 200


@admin_bp.route("/users/<int:user_id>/toggle-status", methods=["POST"])
@admin_required
def toggle_user_status(user_id):
    user = db.get_or_404(User, user_id)
    user.is_active = not user.is_active
    db.session.commit()
    status = "reactivated" if user.is_active else "disabled"
    return jsonify({"message": f"Student account {status}.", "is_active": user.is_active}), 200


@admin_bp.route("/communities", methods=["POST"])
@admin_required
def create_community():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    domain_id = data.get("domain_id")
    description = (data.get("description") or "").strip()

    if not name or not domain_id:
        return jsonify({"error": "Community name and academic branch are required."}), 400

    if Community.query.filter_by(name=name).first():
        return jsonify({"error": "A community with this name already exists."}), 400

    community = Community(name=name, domain_id=int(domain_id), description=description, is_branch_default=False)
    db.session.add(community)
    db.session.commit()
    return jsonify({"message": "Community created.", "community_id": community.id}), 201


@admin_bp.route("/topics", methods=["POST"])
@admin_required
def create_topic():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    domain_id = data.get("domain_id")

    if not name or not domain_id:
        return jsonify({"error": "Topic name and academic branch are required."}), 400

    if Topic.query.filter_by(name=name).first():
        return jsonify({"error": "A topic with this name already exists."}), 400

    topic = Topic(name=name, domain_id=int(domain_id))
    db.session.add(topic)
    db.session.commit()
    return jsonify({"message": "Topic added.", "topic_id": topic.id}), 201


def _get_admin_id():
    """Extract admin integer ID from Flask-Login session prefix 'admin:N'."""
    from flask_login import current_user
    try:
        return int(str(current_user.get_id()).split(":")[1])
    except Exception:
        return None
