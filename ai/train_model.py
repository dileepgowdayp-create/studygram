"""
Train the StudyGram Educational Content Classifier.

Uses TF-IDF vectorization + Logistic Regression to classify video metadata
as 'educational' or 'non_educational'.

Usage (run from project root with venv active):
    python ai/train_model.py
"""

import json
import os
import sys

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split

# Allow running from project root
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from ai.preprocess import combine_video_text


def train():
    """Train, evaluate, and save the educational content classifier."""

    # ── 1. Load dataset ─────────────────────────────────────────────────────
    dataset_path = os.path.join(os.path.dirname(__file__), "dataset", "studygram_videos_sample.csv")
    print(f"Loading dataset from: {dataset_path}")
    df = pd.read_csv(dataset_path)
    print(f"Total samples: {len(df)}")
    print(f"Label distribution:\n{df['label'].value_counts()}\n")

    # ── 2. Preprocess text ───────────────────────────────────────────────────
    print("Preprocessing and combining text fields...")
    df["combined_text"] = df.apply(
        lambda row: combine_video_text(
            str(row.get("title", "")),
            str(row.get("description", "")),
            str(row.get("hashtags", "")),
            str(row.get("transcript", "")),
            str(row.get("subject_category", "")),
        ),
        axis=1,
    )

    X = df["combined_text"]
    y = df["label"]

    # ── 3. Split into training and test sets ─────────────────────────────────
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )
    print(f"Training samples: {len(X_train)}, Test samples: {len(X_test)}\n")

    # ── 4. TF-IDF vectorization ──────────────────────────────────────────────
    print("Building TF-IDF vectorizer...")
    vectorizer = TfidfVectorizer(
        max_features=3000,
        ngram_range=(1, 2),    # Unigrams + bigrams
        min_df=1,
        max_df=0.95,
    )
    X_train_tfidf = vectorizer.fit_transform(X_train)
    X_test_tfidf = vectorizer.transform(X_test)
    print(f"Vocabulary size: {len(vectorizer.vocabulary_)}")

    # ── 5. Train Logistic Regression classifier ──────────────────────────────
    print("Training Logistic Regression classifier...")
    classifier = LogisticRegression(
        max_iter=1000,
        C=1.0,
        random_state=42,
        class_weight="balanced",  # Handle class imbalance
    )
    classifier.fit(X_train_tfidf, y_train)

    # ── 6. Evaluate the model ────────────────────────────────────────────────
    y_pred = classifier.predict(X_test_tfidf)
    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred, pos_label="educational")
    recall = recall_score(y_test, y_pred, pos_label="educational")
    f1 = f1_score(y_test, y_pred, pos_label="educational")
    cm = confusion_matrix(y_test, y_pred).tolist()

    print("\n" + "=" * 50)
    print("MODEL EVALUATION RESULTS")
    print("=" * 50)
    print(f"Accuracy:  {accuracy:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall:    {recall:.4f}")
    print(f"F1-Score:  {f1:.4f}")
    print(f"\nConfusion Matrix:\n{cm}")
    print(f"\nClassification Report:\n{classification_report(y_test, y_pred)}")

    # ── 7. Save trained model artifacts ──────────────────────────────────────
    model_dir = os.path.join(os.path.dirname(__file__), "saved_models")
    os.makedirs(model_dir, exist_ok=True)

    vectorizer_path = os.path.join(model_dir, "tfidf_vectorizer.joblib")
    classifier_path = os.path.join(model_dir, "edu_classifier.joblib")
    metrics_path = os.path.join(model_dir, "model_metrics.json")

    joblib.dump(vectorizer, vectorizer_path)
    joblib.dump(classifier, classifier_path)

    metrics = {
        "accuracy": round(accuracy, 4),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1_score": round(f1, 4),
        "confusion_matrix": cm,
        "train_samples": len(X_train),
        "test_samples": len(X_test),
        "vocabulary_size": len(vectorizer.vocabulary_),
        "note": "Small sample dataset for academic prototype. Not production-grade.",
    }
    with open(metrics_path, "w") as f:
        json.dump(metrics, f, indent=2)

    print(f"\nSaved vectorizer to:  {vectorizer_path}")
    print(f"Saved classifier to:  {classifier_path}")
    print(f"Saved metrics to:     {metrics_path}")
    print("\nAI classifier training complete!")


if __name__ == "__main__":
    train()
