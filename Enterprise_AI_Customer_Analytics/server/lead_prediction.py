
import sqlite3
from pathlib import Path
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "customer_engagement.db"

def train_model():

    conn = sqlite3.connect(DB_PATH)

    query = """
    SELECT
        l.channel,
        l.response_time_minutes,
        l.status
    FROM leads l
    WHERE LOWER(TRIM(l.status)) IN ('converted', 'lost')
    """

    df = pd.read_sql_query(query, conn)
    conn.close()

    if len(df) < 10:
        raise ValueError("Not enough lead data to train model")

    df["target"] = (
        df["status"].str.lower().str.strip() == "converted"
    ).astype(int)

    encoder = LabelEncoder()
    df["channel"] = encoder.fit_transform(
        df["channel"].fillna("Unknown")
    )

    X = df[["channel", "response_time_minutes"]].fillna(0)
    y = df["target"]

    if y.nunique() < 2:
        raise ValueError("Training data must contain both Converted and Lost leads")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = RandomForestClassifier(
        n_estimators=100,
        random_state=42
    )

    model.fit(X_train, y_train)

    accuracy = model.score(X_test, y_test)

    return model, encoder, accuracy


def predict_lead(channel, response_time_minutes):

    model, encoder, accuracy = train_model()

    channel = str(channel)

    if channel not in encoder.classes_:
        channel = "Unknown"

        if channel not in encoder.classes_:
            channel = encoder.classes_[0]

    encoded_channel = encoder.transform([channel])[0]

    prediction = model.predict([
        [encoded_channel, response_time_minutes]
    ])[0]

    probability = model.predict_proba([
        [encoded_channel, response_time_minutes]
    ])[0][1]

    return {
        "prediction": "Converted" if prediction == 1 else "Not Converted",
        "conversion_probability": round(float(probability) * 100, 2),
        "model_accuracy": round(float(accuracy) * 100, 2)
    }
