"""
Authentication and Student Registration Business Logic.
"""

from werkzeug.security import generate_password_hash
from backend.extensions import db
from backend.models import Community, CommunityMember, Domain, Topic, User, UserInterest
from backend.services.storage_service import save_uploaded_file
from backend.utils.validators import is_valid_email, validate_password


def register_student(form_data, avatar_file, app_config) -> User:
    """
    Create a new student account, store optional avatar, save interests,
    and automatically add the student to their academic branch community.
    """
    full_name = (form_data.get("full_name") or "").strip()
    email = (form_data.get("email") or "").strip().lower()
    password = form_data.get("password") or ""
    confirm_password = form_data.get("confirm_password")
    college = (form_data.get("college") or "").strip()
    year_of_study = (form_data.get("year_of_study") or "").strip()
    domain_id_raw = form_data.get("domain_id")

    if not all([full_name, email, password, college, year_of_study, domain_id_raw]):
        raise ValueError("All required registration fields must be filled.")

    if not is_valid_email(email):
        raise ValueError("Please enter a valid email address.")

    pwd_error = validate_password(password, confirm_password)
    if pwd_error:
        raise ValueError(pwd_error)

    try:
        domain_id = int(domain_id_raw)
    except (TypeError, ValueError) as exc:
        raise ValueError("Please select a valid academic branch.") from exc

    domain = db.session.get(Domain, domain_id)
    if not domain:
        raise ValueError("Selected academic branch does not exist.")

    if User.query.filter_by(email=email).first():
        raise ValueError("An account with this email address already exists.")

    avatar_rel_path = None
    if avatar_file and avatar_file.filename:
        avatar_rel_path, _, _ = save_uploaded_file(
            avatar_file,
            app_config["AVATAR_UPLOAD_FOLDER"],
            app_config["UPLOAD_ROOT"],
            app_config["ALLOWED_IMAGE_EXTENSIONS"],
        )

    user = User(
        full_name=full_name,
        email=email,
        password_hash=generate_password_hash(password),
        college=college,
        domain_id=domain.id,
        year_of_study=year_of_study,
        avatar_path=avatar_rel_path,
        is_active=True,
    )
    db.session.add(user)
    db.session.flush()  # Obtain user.id before linking interests and communities

    # Save optional topic interests
    raw_topics = (form_data.get("topic_ids") or "").strip()
    if raw_topics:
        topic_ids = {int(tid) for tid in raw_topics.split(",") if tid.strip().isdigit()}
        valid_topics = Topic.query.filter(Topic.id.in_(topic_ids)).all() if topic_ids else []
        for topic in valid_topics:
            db.session.add(UserInterest(user_id=user.id, topic_id=topic.id))

    # Automatically add student to their branch default community
    branch_communities = Community.query.filter_by(domain_id=domain.id, is_branch_default=True).all()
    for community in branch_communities:
        db.session.add(CommunityMember(community_id=community.id, user_id=user.id))

    db.session.commit()
    return user
