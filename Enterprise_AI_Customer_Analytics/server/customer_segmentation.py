
def segment_customer(total_messages):
    if total_messages >= 10:
        return "Highly Engaged"
    elif total_messages >= 5:
        return "Moderately Engaged"
    else:
        return "Low Engaged"
