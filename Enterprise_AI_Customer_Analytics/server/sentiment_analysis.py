
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "customer_engagement.db"


def analyze_sentiment(text):
    """
    Analyze customer message sentiment.
    Returns Positive, Negative or Neutral.
    """

    if not text or not text.strip():
        return {
            "sentiment": "Neutral",
            "score": 0.0
        }

    positive_words = [
        "good", "great", "excellent", "happy",
        "love", "best", "thank", "thanks",
        "wonderful", "satisfied", "awesome",
        "helpful", "interested", "success"
    ]

    negative_words = [
        "bad", "poor", "worst", "angry",
        "hate", "problem", "issue", "not",
        "disappointed", "delay", "failed",
        "unhappy", "complaint", "difficult"
    ]

    words = text.lower().split()

    positive_count = sum(
        1 for word in words if word.strip(".,!?") in positive_words
    )

    negative_count = sum(
        1 for word in words if word.strip(".,!?") in negative_words
    )

    score = (positive_count - negative_count) / max(len(words), 1)

    if positive_count > negative_count:
        sentiment = "Positive"
    elif negative_count > positive_count:
        sentiment = "Negative"
    else:
        sentiment = "Neutral"

    return {
        "sentiment": sentiment,
        "score": round(score, 2)
    }


def update_message_sentiments():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    try:
        cursor.execute(
            "SELECT message_id, message_text FROM messages"
        )

        messages = cursor.fetchall()

        for message_id, message_text in messages:
            result = analyze_sentiment(message_text)

            cursor.execute(
                "UPDATE messages SET sentiment = ? WHERE message_id = ?",
                (result["sentiment"], message_id)
            )

        conn.commit()
        return len(messages)

    finally:
        conn.close()
