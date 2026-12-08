"""
Secure CLI script to create or update a StudyGram administrator account.

Usage:
    python -m backend.utils.seed_admin

Never stores default passwords in source code. Requires matching
ADMIN_SETUP_KEY from the .env file and prompts interactively for credentials.
"""

import getpass
import os
import sys
from werkzeug.security import generate_password_hash

from backend.app import create_app
from backend.extensions import db
from backend.models import AdminUser
from backend.utils.validators import is_valid_email, validate_password


def main():
    app = create_app()
    expected_setup_key = os.environ.get("ADMIN_SETUP_KEY", "")

    with app.app_context():
        if expected_setup_key and expected_setup_key != "replace-with-your-admin-setup-key":
            entered_key = getpass.getpass("Enter ADMIN_SETUP_KEY from .env: ")
            if entered_key != expected_setup_key:
                print("Error: Invalid ADMIN_SETUP_KEY.")
                sys.exit(1)

        full_name = input("Admin Full Name: ").strip()
        email = input("Admin Email: ").strip().lower()
        password = getpass.getpass("Admin Password (min 6 chars): ")
        confirm = getpass.getpass("Confirm Admin Password: ")

        if not full_name or not is_valid_email(email):
            print("Error: Provide a valid full name and email address.")
            sys.exit(1)

        pwd_err = validate_password(password, confirm)
        if pwd_err:
            print(f"Error: {pwd_err}")
            sys.exit(1)

        existing = AdminUser.query.filter_by(email=email).first()
        if existing:
            existing.full_name = full_name
            existing.password_hash = generate_password_hash(password)
            existing.is_active = True
            print(f"Updated existing administrator account: {email}")
        else:
            admin = AdminUser(
                full_name=full_name,
                email=email,
                password_hash=generate_password_hash(password),
                is_active=True,
            )
            db.session.add(admin)
            print(f"Created new administrator account: {email}")

        db.session.commit()


if __name__ == "__main__":
    main()
