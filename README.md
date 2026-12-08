# STUDYGRAM – Study-Focused Educational Short-Video Platform

An educational social media platform inspired by the vertical short-video format, built for focused academic learning.

---

## 🚀 Features Completed

1. **Frontend (Responsive UI)**
   - Custom Purple, White & Subtle Light-Grey theme
   - 13 pages: Landing Page, Registration, Login, Home Study Feed, Explore & Search, Upload, Video Details, Communities, Profile, Saved Videos, Notifications, Admin Login, Admin Dashboard.
2. **Backend (Flask REST API)**
   - Modular Blueprints (`auth`, `admin_auth`, `videos`, `interactions`, `search`, `communities`, `users`, `recommendations`, `admin`).
   - Secure session management, Werkzeug password hashing, CSRF protection, and rate limiting.
   - HTTP Range streaming for smooth video playback & seeking.
3. **Database (MySQL + SQLAlchemy ORM)**
   - 18 normalized tables covering users, domains, topics, communities, videos, interactions, watch/search history, moderation logs, and reports.
   - Initialized with engineering branches, subject topics, and learning communities.
4. **AI & Machine Learning (scikit-learn)**
   - Preprocessing + TF-IDF Vectorizer + Logistic Regression Classifier.
   - Automatically scores upload metadata into `APPROVED`, `PENDING_REVIEW`, or `REJECTED`.
   - Evaluation metrics: **80% Accuracy, 88% F1-score**.
5. **Personalized Recommendations**
   - User profile matching based on branch interests, followed topics, followed creators, search history, watch duration, and engagement signals.

---

## 💻 Quick Start & Running Instructions (Windows)

### 1. Start the Flask Application
Open PowerShell in the project directory (`c:\Users\Dileep Y P\OneDrive\Desktop\ans`):
```powershell
.\venv\Scripts\Activate.ps1
python -m backend.app
```
Now open your web browser and navigate to:
👉 **`http://127.0.0.1:5000`**

---

### 2. Administrator Access
To manage content, view moderation queues, and manage communities:
1. Create/seed an admin account if you haven't yet:
   ```powershell
   python -m backend.utils.seed_admin
   ```
2. Navigate to `http://127.0.0.1:5000/admin-login.html` and sign in.

---

### 3. Running Automated Tests
To run the automated test suite:
```powershell
python -m pytest tests/test_studygram.py
```
All tests verify endpoint availability, registration & login flow, duplicate prevention, and AI classification inference.
