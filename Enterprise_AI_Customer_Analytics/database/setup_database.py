
import sqlite3
import pandas as pd
from pathlib import Path

# Project folder location
BASE_DIR = Path(__file__).resolve().parent.parent

# Database location
DB_PATH = BASE_DIR / "database" / "customer_engagement.db"

# Dataset location
DATA_DIR = BASE_DIR / "dataset"

# Connect to SQLite database
conn = sqlite3.connect(DB_PATH)

# Enable foreign key support
conn.execute("PRAGMA foreign_keys = ON")

cursor = conn.cursor()

# Create database tables
tables = {
    "customers": """
        CREATE TABLE IF NOT EXISTS customers (
            customer_id TEXT PRIMARY KEY,
            name TEXT,
            email TEXT,
            phone TEXT,
            created_at TEXT
        )
    """,

    "leads": """
        CREATE TABLE IF NOT EXISTS leads (
            lead_id TEXT PRIMARY KEY,
            customer_id TEXT,
            channel TEXT,
            lead_date TEXT,
            response_time_minutes INTEGER,
            status TEXT,
            failure_reason TEXT,
            FOREIGN KEY(customer_id)
                REFERENCES customers(customer_id)
        )
    """,

    "calls": """
        CREATE TABLE IF NOT EXISTS calls (
            call_id TEXT PRIMARY KEY,
            customer_id TEXT,
            duration_minutes INTEGER,
            call_date TEXT,
            sentiment TEXT,
            FOREIGN KEY(customer_id)
                REFERENCES customers(customer_id)
        )
    """,

    "messages": """
        CREATE TABLE IF NOT EXISTS messages (
            message_id TEXT PRIMARY KEY,
            customer_id TEXT,
            channel TEXT,
            message_text TEXT,
            sentiment TEXT,
            message_date TEXT,
            FOREIGN KEY(customer_id)
                REFERENCES customers(customer_id)
        )
    """,

    "workflows": """
        CREATE TABLE IF NOT EXISTS workflows (
            workflow_id TEXT PRIMARY KEY,
            customer_id TEXT,
            followup_status TEXT,
            followup_date TEXT,
            FOREIGN KEY(customer_id)
                REFERENCES customers(customer_id)
        )
    """,

    "conversions": """
        CREATE TABLE IF NOT EXISTS conversions (
            conversion_id TEXT PRIMARY KEY,
            customer_id TEXT,
            lead_id TEXT,
            conversion_date TEXT,
            amount INTEGER,
            FOREIGN KEY(customer_id)
                REFERENCES customers(customer_id),
            FOREIGN KEY(lead_id)
                REFERENCES leads(lead_id)
        )
    """
}

# Create all tables
for table_name, query in tables.items():
    cursor.execute(query)

conn.commit()

print("Database tables created successfully!")

# Import CSV files into database
files = [
    "customers.csv",
    "leads.csv",
    "calls.csv",
    "messages.csv",
    "workflows.csv",
    "conversions.csv"
]

for filename in files:

    file_path = DATA_DIR / filename

    if file_path.exists():

        df = pd.read_csv(file_path)

        table_name = filename.replace(".csv", "")

        df.to_sql(
            table_name,
            conn,
            if_exists="append",
            index=False
        )

        print(table_name, "data imported successfully!")

    else:
        print("File not found:", filename)

# Display table record counts
print("\nDATABASE SUMMARY")

for table_name in tables:

    count = pd.read_sql_query(
        f"SELECT COUNT(*) AS total FROM {table_name}",
        conn
    )

    print(table_name, ":", count.iloc[0]["total"], "records")

conn.close()

print("\nDATABASE CREATED SUCCESSFULLY!")
