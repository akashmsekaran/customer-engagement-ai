
def detect_intent(text):
    text = text.lower().strip()

    if any(word in text for word in ["price", "cost", "pricing", "how much", "discount"]):
        intent = "Pricing Enquiry"

    elif any(word in text for word in ["complaint", "bad service", "problem", "poor service", "unhappy"]):
        intent = "Complaint"

    elif any(word in text for word in ["help", "support", "not working", "issue", "error"]):
        intent = "Support Request"

    elif any(word in text for word in ["buy", "purchase", "order", "want to buy", "place an order"]):
        intent = "Purchase Interest"

    elif any(word in text for word in ["call me", "contact me", "follow up", "tomorrow", "later"]):
        intent = "Follow-up Request"

    elif any(word in text for word in ["product", "details", "features", "information", "tell me about"]):
        intent = "Product Enquiry"

    else:
        intent = "General Enquiry"

    return intent
