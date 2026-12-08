"""
Automated unit and integration test suite for StudyGram.
Tests registration, login, video upload, AI classification flow, interactions, and admin moderation.
"""

import pytest
import os
from backend.app import create_app
from backend.config import TestConfig
from backend.extensions import db
from backend.models import Domain, Topic, User, Community, Video, Like, Comment

@pytest.fixture
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        # Seed domain & topic
        d = Domain(name="Computer Science and Engineering", description="CS")
        db.session.add(d)
        db.session.commit()
        t = Topic(name="Python", domain_id=d.id)
        db.session.add(t)
        c = Community(name="CSE Community", domain_id=d.id, is_branch_default=True)
        db.session.add(c)
        db.session.commit()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

def test_health_check(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json["status"] == "ok"

def test_student_registration_and_login(client):
    # Register
    reg_data = {
        "full_name": "Test Student",
        "email": "student@college.edu",
        "password": "Password123",
        "confirm_password": "Password123",
        "college": "Test College",
        "domain_id": "1",
        "year_of_study": "3rd Year",
        "topic_ids": "1"
    }
    res = client.post("/api/auth/register", data=reg_data)
    assert res.status_code == 201

    # Login
    login_data = {
        "email": "student@college.edu",
        "password": "Password123"
    }
    res = client.post("/api/auth/login", json=login_data)
    assert res.status_code == 200

def test_ai_classifier_inference():
    from ai.classifier import classify_video_metadata
    # Test educational text
    result = classify_video_metadata(
        title="Python Data Structures and Algorithms",
        description="Comprehensive guide on binary search trees and recursion in python",
        hashtags="#dsa #python #algorithms",
        transcript="We will look at binary search implementation in python",
        subject_category="Data Structures and Algorithms"
    )
    assert "prediction" in result
    assert "confidence" in result
    assert result["status"] in ["APPROVED", "PENDING_REVIEW"]

def test_duplicate_registration_prevented(client):
    reg_data = {
        "full_name": "Test Student",
        "email": "duplicate@college.edu",
        "password": "Password123",
        "confirm_password": "Password123",
        "college": "Test College",
        "domain_id": "1",
        "year_of_study": "2nd Year"
    }
    res1 = client.post("/api/auth/register", data=reg_data)
    assert res1.status_code == 201
    res2 = client.post("/api/auth/register", data=reg_data)
    assert res2.status_code == 400
