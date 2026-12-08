"""
Text preprocessing utilities for the AI educational content classifier.
Cleans and normalizes video metadata text before TF-IDF vectorization.
"""

import re
import string


# Common English stopwords (lightweight list — avoids requiring full NLTK download)
STOPWORDS = {
    "i", "me", "my", "myself", "we", "our", "ours", "ourselves", "you", "your",
    "yours", "yourself", "yourselves", "he", "him", "his", "himself", "she", "her",
    "hers", "herself", "it", "its", "itself", "they", "them", "their", "theirs",
    "themselves", "what", "which", "who", "whom", "this", "that", "these", "those",
    "am", "is", "are", "was", "were", "be", "been", "being", "have", "has", "had",
    "having", "do", "does", "did", "doing", "a", "an", "the", "and", "but", "if",
    "or", "because", "as", "until", "while", "of", "at", "by", "for", "with",
    "about", "against", "between", "through", "during", "before", "after", "above",
    "below", "to", "from", "up", "down", "in", "out", "on", "off", "over", "under",
    "again", "further", "then", "once", "here", "there", "when", "where", "why",
    "how", "all", "both", "each", "few", "more", "most", "other", "some", "such",
    "no", "nor", "not", "only", "own", "same", "so", "than", "too", "very", "s",
    "t", "can", "will", "just", "don", "should", "now", "d", "ll", "m", "o", "re",
    "ve", "y", "ain", "aren", "couldn", "didn", "doesn", "hadn", "hasn", "haven",
    "isn", "ma", "mightn", "mustn", "needn", "shan", "shouldn", "wasn", "weren",
    "won", "wouldn",
}


def clean_text(text: str) -> str:
    """
    Clean and normalize text for ML classification:
    1. Lowercase everything
    2. Remove hashtag symbols but keep the word
    3. Remove punctuation and special characters
    4. Remove extra whitespace
    5. Remove stopwords
    """
    if not text:
        return ""

    # Lowercase
    text = text.lower()

    # Remove # symbols but keep the hashtag word (e.g., #python → python)
    text = text.replace("#", " ")

    # Remove URLs
    text = re.sub(r"https?://\S+", " ", text)

    # Remove punctuation
    text = text.translate(str.maketrans("", "", string.punctuation))

    # Remove digits (optional — keep them for now as they can be meaningful)
    # text = re.sub(r"\d+", " ", text)

    # Remove extra whitespace
    text = re.sub(r"\s+", " ", text).strip()

    # Remove stopwords
    words = text.split()
    words = [w for w in words if w not in STOPWORDS and len(w) > 1]

    return " ".join(words)


def combine_video_text(title: str, description: str, hashtags: str,
                       transcript: str, subject_category: str) -> str:
    """
    Combine all video metadata fields into a single text string for classification.
    Title and subject are weighted more by repeating them.
    """
    parts = [
        title or "",
        title or "",           # Repeat title for extra weight
        description or "",
        hashtags or "",
        transcript or "",
        subject_category or "",
        subject_category or "",  # Repeat subject for extra weight
    ]
    combined = " ".join(parts)
    return clean_text(combined)
