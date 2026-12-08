"""
Content Moderation Service.

Connects uploaded video metadata to the AI classifier (built in Phase 5)
and records both AI and Administrator decisions in moderation_logs.
"""

from backend.extensions import db
from backend.models import ModerationLog
from backend.services.notification_service import create_notification


def classify_uploaded_video(video, app_config) -> None:
    """
    Classify video educational relevance and assign initial status.

    Before the Phase 5 AI model is trained, safely queues uploads as
    PENDING_REVIEW instead of guessing or faking model confidence.
    """
    approve_threshold = app_config.get("AI_APPROVE_THRESHOLD", 0.70)
    reject_threshold = app_config.get("AI_REJECT_THRESHOLD", 0.35)

    try:
        from ai.classifier import classify_video_metadata

        result = classify_video_metadata(
            title=video.title,
            description=video.description,
            hashtags=video.hashtags,
            transcript=video.transcript or "",
            subject_category=video.subject_category,
            approve_threshold=approve_threshold,
            reject_threshold=reject_threshold,
        )
        video.status = result["status"]
        video.ai_prediction = result["prediction"]
        video.ai_confidence_score = result["confidence"]
        note = result.get("note", "Classified by TF-IDF + Logistic Regression model.")
    except (ImportError, FileNotFoundError):
        video.status = "PENDING_REVIEW"
        video.ai_prediction = "MODEL_NOT_TRAINED"
        video.ai_confidence_score = 0.0
        note = "AI model artifact not yet trained; queued for administrator review."

    db.session.add(
        ModerationLog(
            video_id=video.id,
            source="AI",
            decision=video.status,
            confidence_score=video.ai_confidence_score,
            note=note[:300],
        )
    )

    if video.status == "APPROVED":
        msg = f"Your video '{video.title}' was approved by AI verification and is now live."
    elif video.status == "REJECTED":
        msg = f"Your video '{video.title}' was flagged as non-educational and was not published."
    else:
        msg = f"Your video '{video.title}' is pending administrator review before publishing."

    create_notification(
        user_id=video.creator_id,
        message=msg,
        notification_type="MODERATION",
        related_video_id=video.id,
    )


def apply_admin_decision(video, admin_user, decision: str, note: str = "") -> None:
    """Apply a manual APPROVED or REJECTED decision from an administrator."""
    video.status = decision
    db.session.add(
        ModerationLog(
            video_id=video.id,
            admin_id=admin_user.id,
            source="ADMIN",
            decision=decision,
            confidence_score=video.ai_confidence_score,
            note=(note or f"Manual {decision.lower()} by admin.")[:300],
        )
    )

    verb = "approved" if decision == "APPROVED" else "rejected"
    create_notification(
        user_id=video.creator_id,
        message=f"An administrator {verb} your video '{video.title}'.",
        notification_type="MODERATION",
        related_video_id=video.id,
    )
    db.session.commit()
