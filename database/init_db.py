"""
Database initialization script for StudyGram.

This script:
  1. Creates all 18 SQLAlchemy ORM tables in MySQL.
  2. Loads seed data (domains, topics, communities) from seed_data.sql.

Usage (run from project root with venv active):
    python database/init_db.py
"""

import os
import sys

# Allow running from project root
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.app import create_app
from backend.extensions import db
from backend.models import *  # Ensures all models are registered


def init_database():
    app = create_app()

    with app.app_context():
        print("Creating all database tables via SQLAlchemy ORM...")
        db.create_all()
        print("Tables created successfully.\n")

        seed_path = os.path.join(os.path.dirname(__file__), "seed_data.sql")
        if os.path.exists(seed_path):
            print("Loading seed data (domains, topics, communities)...")
            with open(seed_path, encoding="utf-8") as f:
                raw_sql = f.read()

            # Split on semicolons and execute each non-empty statement
            statements = [s.strip() for s in raw_sql.split(";") if s.strip() and not s.strip().startswith("--")]
            conn = db.engine.connect()
            from sqlalchemy import text
            with conn.begin():
                for stmt in statements:
                    try:
                        conn.execute(text(stmt))
                    except Exception as exc:
                        print(f"  Warning: {exc}")

            conn.close()
            print("Seed data loaded.\n")
        else:
            print("seed_data.sql not found, skipping seed step.\n")

        print("StudyGram database is ready!")
        print("\nNext step: create an administrator account by running:")
        print("    python -m backend.utils.seed_admin\n")


if __name__ == "__main__":
    init_database()
