"""
StudyGram Educational Content Classifier (Inference Module).

Loads the trained TF-IDF vectorizer and Logistic Regression model to classify
uploaded video metadata as educational or non-educational.

Called by backend/services/moderation_service.py during the upload workflow.
"""

import os
import joblib
from ai.preprocess import combine_video_text

# ── Lazy-load model artifacts (loaded once on first call) ────────────────────
_vectorizer = None
_classifier = None
_model_loaded = False


def _load_model():
    """Load saved TF-IDF vectorizer and Logistic Regression classifier."""
    global _vectorizer, _classifier, _model_loaded

    model_dir = os.path.join(os.path.dirname(__file__), "saved_models")
    vec_path = os.path.join(model_dir, "tfidf_vectorizer.joblib")
    clf_path = os.path.join(model_dir, "edu_classifier.joblib")

    if not os.path.exists(vec_path) or not os.path.exists(clf_path):
        raise FileNotFoundError(
            f"AI model files not found in {model_dir}. "
            "Run 'python ai/train_model.py' first to train the classifier."
        )

    _vectorizer = joblib.load(vec_path)
    _classifier = joblib.load(clf_path)
    _model_loaded = True


def classify_video_metadata(
    title: str,
    description: str,
    hashtags: str,
    transcript: str,
    subject_category: str,
    approve_threshold: float = 0.70,
    reject_threshold: float = 0.35,
) -> dict:
    """
    Classify whether video metadata text is educational or non-educational.

    Returns:
        dict with keys:
            - prediction: 'educational' or 'non_educational'
            - confidence: float 0.0–1.0 (probability of being educational)
            - status: 'APPROVED', 'REJECTED', or 'PENDING_REVIEW'
            - note: explanation string
    """
    global _model_loaded

    if not _model_loaded:
        _load_model()

    # Combine and clean all text fields
    combined_text = combine_video_text(title, description, hashtags, transcript, subject_category)

    if not combined_text.strip():
        return {
            "prediction": "non_educational",
            "confidence": 0.0,
            "status": "PENDING_REVIEW",
            "note": "No meaningful text provided for classification.",
        }

    # Transform text using the trained TF-IDF vectorizer
    text_vector = _vectorizer.transform([combined_text])

    # Get prediction and probability
    prediction = _classifier.predict(text_vector)[0]
    probabilities = _classifier.predict_proba(text_vector)[0]

    # Find the probability for the 'educational' class
    class_labels = list(_classifier.classes_)
    if "educational" in class_labels:
        edu_index = class_labels.index("educational")
        edu_confidence = float(probabilities[edu_index])
    else:
        edu_confidence = float(max(probabilities))

    # Determine status based on confidence thresholds
    if edu_confidence >= approve_threshold:
        status = "APPROVED"
        note = f"Educational content detected with {edu_confidence:.0%} confidence. Auto-approved."
    elif edu_confidence <= reject_threshold:
        status = "REJECTED"
        note = f"Non-educational content detected with {1 - edu_confidence:.0%} confidence. Auto-rejected."
    else:
        status = "PENDING_REVIEW"
        note = f"Uncertain classification ({edu_confidence:.0%} confidence). Queued for admin review."

    return {
        "prediction": prediction,
        "confidence": round(edu_confidence, 4),
        "status": status,
        "note": note,
    }
