
def predict_churn(total_calls, total_messages, days_inactive):
    """
    Simple rule-based customer churn prediction.
    """

    churn_score = 0

    if total_calls <= 1:
        churn_score += 30

    if total_messages <= 1:
        churn_score += 30

    if days_inactive >= 30:
        churn_score += 40

    if churn_score >= 50:
        prediction = "High Risk"
    else:
        prediction = "Low Risk"

    return {
        "prediction": prediction,
        "churn_probability": churn_score,
        "recommendation": (
            "Contact customer immediately"
            if churn_score >= 50
            else "Continue regular engagement"
        )
    }
