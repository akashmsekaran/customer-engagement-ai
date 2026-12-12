
import pandas as pd
import random
from datetime import datetime, timedelta
from pathlib import Path

random.seed(42)

# Dataset folder location
output_folder = Path(__file__).parent

names = [
    "Arun", "Priya", "Kumar", "Divya", "Ravi",
    "Meena", "Karthik", "Sneha", "Vijay", "Anitha",
    "Rahul", "Swathi", "Ajay", "Nithya", "Suresh"
]

channels = ["WhatsApp", "Call"]
sentiments = ["Positive", "Negative", "Neutral"]
reasons = [
    "High Price",
    "Late Response",
    "No Follow-up",
    "Product Not Suitable",
    "Not Interested"
]

customers = []
leads = []
calls = []
messages = []
workflows = []
conversions = []

today = datetime.now()

for i in range(1, 101):

    customer_id = f"CUST{i:03d}"
    lead_id = f"LEAD{i:03d}"

    name = random.choice(names)
    channel = random.choice(channels)
    lead_date = today - timedelta(days=random.randint(1, 90))

    converted = random.random() < 0.35
    status = "Converted" if converted else random.choice(
        ["Pending", "Lost"]
    )

    sentiment = random.choice(sentiments)
    response_time = random.randint(5, 240)
    reason = None if converted else random.choice(reasons)

    # Customers
    customers.append({
        "customer_id": customer_id,
        "name": name,
        "email": f"{name.lower()}{i}@example.com",
        "phone": f"900000{i:04d}",
        "created_at": lead_date
    })

    # Leads
    leads.append({
        "lead_id": lead_id,
        "customer_id": customer_id,
        "channel": channel,
        "lead_date": lead_date,
        "response_time_minutes": response_time,
        "status": status,
        "failure_reason": reason
    })

    # Calls
    for j in range(random.randint(0, 2)):
        calls.append({
            "call_id": f"CALL{i}_{j+1}",
            "customer_id": customer_id,
            "duration_minutes": random.randint(1, 20),
            "call_date": lead_date + timedelta(days=j),
            "sentiment": sentiment
        })

    # Messages
    for j in range(random.randint(1, 3)):
        messages.append({
            "message_id": f"MSG{i}_{j+1}",
            "customer_id": customer_id,
            "channel": channel,
            "message_text": random.choice([
                "I am interested in your product",
                "Please share the price details",
                "I am happy with your service",
                "I am not satisfied with the service",
                "I need more information"
            ]),
            "sentiment": sentiment,
            "message_date": lead_date + timedelta(days=j)
        })

    # Follow-up workflows
    for j in range(random.randint(1, 2)):
        completed = random.choice([True, False])

        workflows.append({
            "workflow_id": f"WF{i}_{j+1}",
            "customer_id": customer_id,
            "followup_status": "Completed" if completed else "Pending",
            "followup_date": lead_date + timedelta(days=j+1)
        })

    # Conversions
    if converted:
        conversions.append({
            "conversion_id": f"CONV{i:03d}",
            "customer_id": customer_id,
            "lead_id": lead_id,
            "conversion_date": lead_date + timedelta(days=5),
            "amount": random.randint(1000, 10000)
        })

# Save all datasets
datasets = {
    "customers.csv": customers,
    "leads.csv": leads,
    "calls.csv": calls,
    "messages.csv": messages,
    "workflows.csv": workflows,
    "conversions.csv": conversions
}

for filename, data in datasets.items():
    pd.DataFrame(data).to_csv(
        output_folder / filename,
        index=False
    )

print("================================")
print("CUSTOMER DATASET CREATED!")
print("================================")

for filename, data in datasets.items():
    print(filename, ":", len(data), "records")

print("All files saved successfully!")
