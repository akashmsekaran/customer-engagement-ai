
import sqlite3
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "customer_engagement.db"


def get_columns(conn, table):
    return [
        row[1]
        for row in conn.execute(
            f'PRAGMA table_info("{table}")'
        ).fetchall()
    ]


def find_date_column(columns):
    candidates = [
        "created_at", "lead_date", "date",
        "call_date", "message_date", "updated_at"
    ]

    for column in candidates:
        if column in columns:
            return column

    return None


def get_monthly_leads(conn):
    columns = get_columns(conn, "leads")
    date_col = find_date_column(columns)

    if not date_col:
        return []

    query = f'''
        SELECT
            strftime('%Y-%m', "{date_col}") AS month,
            COUNT(*) AS total_leads,
            SUM(
                CASE WHEN LOWER(TRIM(status)) = 'converted'
                THEN 1 ELSE 0 END
            ) AS converted_leads
        FROM leads
        WHERE "{date_col}" IS NOT NULL
        GROUP BY month
        HAVING month IS NOT NULL
        ORDER BY month DESC
        LIMIT 2
    '''

    return conn.execute(query).fetchall()


def business_overview(conn):
    tables = ["customers", "leads", "calls", "messages"]
    result = []

    for table in tables:
        count = conn.execute(
            f'SELECT COUNT(*) FROM "{table}"'
        ).fetchone()[0]

        result.append(f"Total {table.title()}: {count}")

    return "Business Overview:\n" + "\n".join(result)


def conversion_analysis(conn):
    total = conn.execute(
        "SELECT COUNT(*) FROM leads"
    ).fetchone()[0]

    converted = conn.execute("""
        SELECT COUNT(*) FROM leads
        WHERE LOWER(TRIM(status)) = 'converted'
    """).fetchone()[0]

    rate = converted / total * 100 if total else 0

    monthly = get_monthly_leads(conn)

    answer = (
        f"Total Leads: {total}\n"
        f"Converted Leads: {converted}\n"
        f"Overall Conversion Rate: {rate:.2f}%\n"
    )

    if len(monthly) >= 2:
        current = monthly[0]
        previous = monthly[1]

        current_rate = (
            current["converted_leads"] /
            current["total_leads"] * 100
            if current["total_leads"] else 0
        )

        previous_rate = (
            previous["converted_leads"] /
            previous["total_leads"] * 100
            if previous["total_leads"] else 0
        )

        difference = current_rate - previous_rate

        answer += (
            f"\nLatest Month: {current['month']}"
            f"\nLatest Conversion Rate: {current_rate:.2f}%"
            f"\nPrevious Month: {previous['month']}"
            f"\nPrevious Conversion Rate: {previous_rate:.2f}%"
        )

        if difference < 0:
            answer += (
                f"\nConversion rate decreased by "
                f"{abs(difference):.2f} percentage points."
            )
        elif difference > 0:
            answer += (
                f"\nConversion rate increased by "
                f"{difference:.2f} percentage points."
            )
        else:
            answer += "\nConversion rate remained unchanged."
    else:
        answer += "\nNot enough monthly lead records to compare conversion rates."

    return answer


def monthly_comparison(conn):
    monthly = get_monthly_leads(conn)

    if len(monthly) < 2:
        return "At least two months of dated lead records are required."

    answer = ["Monthly Business Comparison:"]

    for row in reversed(monthly):
        total = row["total_leads"]
        converted = row["converted_leads"]
        rate = converted / total * 100 if total else 0

        answer.append(
            f"\nMonth: {row['month']}"
            f"\nTotal Leads: {total}"
            f"\nConverted Leads: {converted}"
            f"\nConversion Rate: {rate:.2f}%"
        )

    return "\n".join(answer)


def dropoff_analysis(conn):
    activity_parts = []

    for table, date_column in [
        ("messages", "message_date"),
        ("calls", "call_date")
    ]:
        columns = get_columns(conn, table)

        if "customer_id" in columns and date_column in columns:
            activity_parts.append(
                f'''
                SELECT customer_id, MAX("{date_column}") AS activity_date
                FROM "{table}"
                GROUP BY customer_id
                '''
            )

    if not activity_parts:
        return "Call and message activity dates are unavailable."

    activity_query = " UNION ALL ".join(activity_parts)

    query = f'''
        SELECT
            c.customer_id,
            MAX(a.activity_date) AS last_activity
        FROM customers c
        LEFT JOIN ({activity_query}) a
            ON c.customer_id = a.customer_id
        GROUP BY c.customer_id
    '''

    rows = conn.execute(query).fetchall()

    inactive = 0
    active = 0
    no_activity = 0

    for row in rows:
        last_activity = row["last_activity"]

        if not last_activity:
            no_activity += 1
            inactive += 1
            continue

        try:
            activity_date = datetime.fromisoformat(
                str(last_activity).replace("Z", "+00:00")
            )

            if activity_date.tzinfo:
                activity_date = activity_date.replace(tzinfo=None)

            days = (datetime.now() - activity_date).days

            if days >= 30:
                inactive += 1
            else:
                active += 1

        except (ValueError, TypeError):
            continue

    return (
        f"Customer Drop-off Analysis:\n"
        f"Total Customers: {len(rows)}\n"
        f"Inactive for 30+ days or no recorded activity: {inactive}\n"
        f"Active Customers: {active}\n"
        f"Customers with no recorded activity: {no_activity}\n"
        "Note: This is an activity-based inactivity estimate, not confirmed churn."
    )


def failure_analysis(conn):
    columns = get_columns(conn, "leads")

    if "failure_reason" not in columns:
        return "Failure reason column is not available in the leads table."

    rows = conn.execute("""
        SELECT TRIM(failure_reason) AS reason,
               COUNT(*) AS total
        FROM leads
        WHERE failure_reason IS NOT NULL
          AND TRIM(failure_reason) != ''
        GROUP BY TRIM(failure_reason)
        ORDER BY total DESC
    """).fetchall()

    if not rows:
        return "No recorded lead failure reasons are available."

    total_failures = sum(row["total"] for row in rows)

    answer = [
        "Failed Conversion Reasons:",
        f"Total Recorded Failure Reasons: {total_failures}"
    ]

    for row in rows:
        percentage = row["total"] / total_failures * 100
        answer.append(
            f"{row['reason']}: {row['total']} ({percentage:.1f}%)"
        )

    answer.append(
        "\nRecommendation: Review the most frequent failure reason "
        "and improve the related sales process."
    )

    return "\n".join(answer)


def voice_call_analysis(conn):
    columns = get_columns(conn, "calls")

    if "duration_minutes" not in columns:
        return "Call duration information is unavailable."

    result = conn.execute("""
        SELECT
            COUNT(*) AS total_calls,
            ROUND(AVG(duration_minutes), 2) AS avg_duration
        FROM calls
    """).fetchone()

    answer = (
        f"Total Voice Calls: {result['total_calls']}\n"
        f"Average Call Duration: {result['avg_duration'] or 0} minutes"
    )

    if "sentiment" in columns:
        rows = conn.execute("""
            SELECT sentiment, COUNT(*) AS total
            FROM calls
            GROUP BY sentiment
        """).fetchall()

        answer += "\nCall Sentiment Summary:\n"
        answer += "\n".join(
            f"{row['sentiment']}: {row['total']}"
            for row in rows
        )

    return answer


def answer_question(question: str):
    q = question.lower().strip()

    if not q:
        return "Please enter a question."

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    try:
        # FAILURE REASONS - check BEFORE conversion
        if any(word in q for word in [
            "failure", "failed conversion",
            "failure reasons", "why are leads failing",
            "why leads failed", "reason for failure"
        ]):
            return failure_analysis(conn)

        # MONTHLY COMPARISON
        elif any(word in q for word in [
            "monthly comparison", "compare months",
            "compare this month", "month comparison",
            "monthly business"
        ]):
            return monthly_comparison(conn)

        # CUSTOMER DROP-OFF
        elif any(word in q for word in [
            "drop off", "drop-off", "dropping off",
            "customers leaving", "inactive customers"
        ]):
            return dropoff_analysis(conn)

        # VOICE CALL ANALYTICS
        elif any(word in q for word in [
            "voice call", "call duration",
            "call sentiment", "total calls"
        ]):
            return voice_call_analysis(conn)

        # CONVERSION ANALYSIS
        elif any(word in q for word in [
            "conversion", "converted", "conversion rate"
        ]):
            return conversion_analysis(conn)

        # BUSINESS OVERVIEW
        elif any(word in q for word in [
            "overview", "business summary",
            "business report", "dashboard summary"
        ]):
            return business_overview(conn)

        # SENTIMENT ANALYSIS
        elif "sentiment" in q or any(word in q for word in [
            "positive messages", "negative messages",
            "neutral messages"
        ]):
            if "positive" in q:
                sentiment = "Positive"
            elif "negative" in q:
                sentiment = "Negative"
            elif "neutral" in q:
                sentiment = "Neutral"
            else:
                rows = conn.execute("""
                    SELECT sentiment, COUNT(*) AS total
                    FROM messages
                    GROUP BY sentiment
                """).fetchall()

                if not rows:
                    return "No sentiment data available."

                return "Sentiment Summary:\n" + "\n".join(
                    f"{row['sentiment']}: {row['total']}"
                    for row in rows
                )

            count = conn.execute("""
                SELECT COUNT(*) FROM messages
                WHERE LOWER(TRIM(sentiment)) = ?
            """, (sentiment.lower(),)).fetchone()[0]

            return f"Total {sentiment} messages: {count}"

        # CUSTOMER COUNT
        elif "customer" in q or "client" in q:
            count = conn.execute(
                "SELECT COUNT(*) FROM customers"
            ).fetchone()[0]
            return f"Total customers: {count}"

        # LEAD COUNT
        elif "lead" in q:
            if "converted" in q:
                count = conn.execute("""
                    SELECT COUNT(*) FROM leads
                    WHERE LOWER(TRIM(status)) = 'converted'
                """).fetchone()[0]
                return f"Total converted leads: {count}"

            count = conn.execute(
                "SELECT COUNT(*) FROM leads"
            ).fetchone()[0]
            return f"Total leads: {count}"

        # MESSAGE COUNT
        elif "message" in q:
            count = conn.execute(
                "SELECT COUNT(*) FROM messages"
            ).fetchone()[0]
            return f"Total messages: {count}"

        else:
            return (
                "Welcome to AI Business Analytics Assistant!\n\n"
                "You can ask:\n"
                "1. Give business overview.\n"
                "2. What is the conversion rate?\n"
                "3. Why did conversion rate decrease?\n"
                "4. Compare this month and last month.\n"
                "5. Why are customers dropping off?\n"
                "6. What are the failed conversion reasons?\n"
                "7. How many voice calls are there?\n"
                "8. What is the call sentiment summary?\n"
                "9. How many customers are there?\n"
                "10. What is the sentiment summary?"
            )

    except sqlite3.Error as e:
        return f"Database error: {str(e)}"

    finally:
        conn.close()
