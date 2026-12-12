
import sqlite3
from pathlib import Path
from datetime import datetime

# Database path
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "customer_engagement.db"


# ==========================================
# 1. REACTIVATION ANALYTICS
# ==========================================

def get_reactivation_analytics(conn):

    result = conn.execute(
        """
        SELECT DISTINCT
            strftime('%Y-%m', activity_date) AS month,
            customer_id
        FROM (
            SELECT customer_id, call_date AS activity_date
            FROM calls
            UNION ALL
            SELECT customer_id, message_date AS activity_date
            FROM messages
        )
        WHERE activity_date IS NOT NULL
        AND customer_id IS NOT NULL
        ORDER BY month
        """
    ).fetchall()

    monthly_customers = {}

    for row in result:
        month = row["month"]
        if month is None:
            continue
        monthly_customers.setdefault(month, set())
        monthly_customers[month].add(row["customer_id"])

    months = sorted(monthly_customers.keys())

    total_reactivated = 0
    total_eligible = 0
    monthly_data = []

    for month in months:

        current_month = datetime.strptime(month, "%Y-%m")

        if current_month.month == 1:
            previous_month = f"{current_month.year - 1}-12"
        else:
            previous_month = (
                f"{current_month.year}-{current_month.month - 1:02d}"
            )

        current_active = monthly_customers.get(month, set())
        previous_active = monthly_customers.get(previous_month, set())

        earlier_active = set()

        for old_month in months:
            if old_month < previous_month:
                earlier_active.update(monthly_customers[old_month])

        eligible_customers = earlier_active - previous_active
        reactivated_customers = current_active & eligible_customers

        eligible_count = len(eligible_customers)
        reactivated_count = len(reactivated_customers)

        rate = (
            reactivated_count / eligible_count * 100
            if eligible_count > 0 else 0
        )

        total_eligible += eligible_count
        total_reactivated += reactivated_count

        monthly_data.append({
            "month": month,
            "eligible_inactive_customers": eligible_count,
            "reactivated_customers": reactivated_count,
            "reactivation_rate": round(rate, 2)
        })

    overall_rate = (
        total_reactivated / total_eligible * 100
        if total_eligible > 0 else 0
    )

    return {
        "reactivation_rate": round(overall_rate, 2),
        "total_reactivated_customers": total_reactivated,
        "monthly_reactivation": monthly_data
    }


# ==========================================
# 2. DETAILED ANALYTICS
# ==========================================

def get_analytics():

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    try:
        total_customers = conn.execute(
            "SELECT COUNT(*) FROM customers"
        ).fetchone()[0]

        total_leads = conn.execute(
            "SELECT COUNT(*) FROM leads"
        ).fetchone()[0]

        converted_leads = conn.execute(
            """
            SELECT COUNT(*)
            FROM leads
            WHERE LOWER(TRIM(status)) = 'converted'
            """
        ).fetchone()[0]

        conversion_rate = (
            converted_leads / total_leads * 100
            if total_leads > 0 else 0
        )

        avg_response_time = conn.execute(
            """
            SELECT AVG(response_time_minutes)
            FROM leads
            WHERE response_time_minutes IS NOT NULL
            """
        ).fetchone()[0]

        total_workflows = conn.execute(
            "SELECT COUNT(*) FROM workflows"
        ).fetchone()[0]

        completed_followups = conn.execute(
            """
            SELECT COUNT(*)
            FROM workflows
            WHERE LOWER(TRIM(followup_status))
            IN ('completed', 'complete', 'done')
            """
        ).fetchone()[0]

        followup_rate = (
            completed_followups / total_workflows * 100
            if total_workflows > 0 else 0
        )

        engaged_customers = conn.execute(
            """
            SELECT COUNT(DISTINCT customer_id)
            FROM (
                SELECT customer_id FROM calls
                UNION
                SELECT customer_id FROM messages
            )
            """
        ).fetchone()[0]

        engagement_rate = (
            engaged_customers / total_customers * 100
            if total_customers > 0 else 0
        )

        call_sentiments = conn.execute(
            """
            SELECT sentiment, COUNT(*) AS total
            FROM calls
            GROUP BY sentiment
            """
        ).fetchall()

        message_sentiments = conn.execute(
            """
            SELECT sentiment, COUNT(*) AS total
            FROM messages
            GROUP BY sentiment
            """
        ).fetchall()

        failure_reasons = conn.execute(
            """
            SELECT failure_reason, COUNT(*) AS total
            FROM leads
            WHERE LOWER(TRIM(status)) != 'converted'
            AND failure_reason IS NOT NULL
            AND TRIM(failure_reason) != ''
            GROUP BY failure_reason
            ORDER BY total DESC
            """
        ).fetchall()

        reactivation = get_reactivation_analytics(conn)

        return {
            "total_customers": total_customers,
            "total_leads": total_leads,
            "converted_leads": converted_leads,
            "conversion_rate": round(conversion_rate, 2),

            "average_response_time_minutes": round(
                avg_response_time, 2
            ) if avg_response_time is not None else 0,

            "total_workflows": total_workflows,
            "completed_followups": completed_followups,
            "followup_completion_rate": round(followup_rate, 2),

            "engaged_customers": engaged_customers,
            "customer_engagement_rate": round(engagement_rate, 2),

            "call_sentiments": [dict(row) for row in call_sentiments],
            "message_sentiments": [dict(row) for row in message_sentiments],
            "failure_reasons": [dict(row) for row in failure_reasons],

            "reactivation_rate": reactivation["reactivation_rate"],
            "total_reactivated_customers": reactivation[
                "total_reactivated_customers"
            ],
            "monthly_reactivation": reactivation["monthly_reactivation"]
        }

    finally:
        conn.close()


# ==========================================
# 3. MONTHLY LEADS ANALYTICS
# ==========================================

def get_monthly_analytics():

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    try:
        monthly_leads = conn.execute(
            """
            SELECT
                strftime('%Y-%m', lead_date) AS month,
                COUNT(*) AS total_leads
            FROM leads
            GROUP BY month
            ORDER BY month
            """
        ).fetchall()

        return {
            "monthly_leads": [dict(row) for row in monthly_leads]
        }

    finally:
        conn.close()


# ==========================================
# 4. MONTHLY CONVERSION ANALYTICS
# ==========================================

def get_monthly_conversion_analytics():

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    try:
        monthly_conversions = conn.execute(
            """
            SELECT
                strftime('%Y-%m', conversion_date) AS month,
                COUNT(*) AS total_conversions
            FROM conversions
            GROUP BY month
            ORDER BY month
            """
        ).fetchall()

        return {
            "monthly_conversions": [
                dict(row) for row in monthly_conversions
            ]
        }

    finally:
        conn.close()


# ==========================================
# 5. MONTHLY CONVERSION RATE
# ==========================================

def get_monthly_conversion_rate():

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    try:
        result = conn.execute(
            """
            SELECT
                strftime('%Y-%m', l.lead_date) AS month,
                COUNT(DISTINCT l.lead_id) AS total_leads,
                COUNT(DISTINCT c.lead_id) AS converted_leads
            FROM leads l
            LEFT JOIN conversions c
                ON l.lead_id = c.lead_id
            GROUP BY month
            ORDER BY month
            """
        ).fetchall()

        data = []

        for row in result:
            total = row["total_leads"]
            converted = row["converted_leads"]

            rate = converted / total * 100 if total > 0 else 0

            data.append({
                "month": row["month"],
                "total_leads": total,
                "converted_leads": converted,
                "conversion_rate": round(rate, 2)
            })

        return {"monthly_conversion_rate": data}

    finally:
        conn.close()


# ==========================================
# 6. ADVANCED CONVERSION ANALYSIS
# ==========================================

def get_advanced_conversion_analysis():

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    try:

        # 1. CHANNEL-WISE CONVERSION ANALYSIS
        channel_data = conn.execute(
            """
            SELECT
                channel,
                COUNT(*) AS total_leads,
                SUM(
                    CASE
                        WHEN LOWER(TRIM(status)) = 'converted'
                        THEN 1 ELSE 0
                    END
                ) AS converted_leads,
                ROUND(
                    100.0 * SUM(
                        CASE
                            WHEN LOWER(TRIM(status)) = 'converted'
                            THEN 1 ELSE 0
                        END
                    ) / COUNT(*), 2
                ) AS conversion_rate
            FROM leads
            GROUP BY channel
            ORDER BY conversion_rate DESC
            """
        ).fetchall()

        # 2. LEAD STATUS ANALYSIS
        status_data = conn.execute(
            """
            SELECT
                status,
                COUNT(*) AS total
            FROM leads
            GROUP BY status
            ORDER BY total DESC
            """
        ).fetchall()

        # 3. FAILURE REASON ANALYSIS
        failure_data = conn.execute(
            """
            SELECT
                failure_reason,
                COUNT(*) AS total
            FROM leads
            WHERE LOWER(TRIM(status)) != 'converted'
            AND failure_reason IS NOT NULL
            AND TRIM(failure_reason) != ''
            GROUP BY failure_reason
            ORDER BY total DESC
            """
        ).fetchall()

        # 4. BEST PERFORMING CHANNEL
        best_channel = (
            dict(channel_data[0]) if channel_data else None
        )

        return {
            "channel_conversion": [
                dict(row) for row in channel_data
            ],
            "lead_status": [
                dict(row) for row in status_data
            ],
            "failure_reasons": [
                dict(row) for row in failure_data
            ],
            "best_performing_channel": best_channel
        }

    finally:
        conn.close()


# ==========================================
# 7. FOLLOW-UP PERFORMANCE
# ==========================================

def get_followup_performance():

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    try:
        result = conn.execute(
            """
            SELECT
                strftime('%Y-%m', followup_date) AS month,
                COUNT(*) AS total_followups,
                SUM(
                    CASE
                        WHEN LOWER(TRIM(followup_status))
                        IN ('completed', 'complete', 'done')
                        THEN 1
                        ELSE 0
                    END
                ) AS completed_followups
            FROM workflows
            GROUP BY month
            ORDER BY month
            """
        ).fetchall()

        data = []

        for row in result:
            total = row["total_followups"]
            completed = row["completed_followups"] or 0

            rate = completed / total * 100 if total > 0 else 0

            data.append({
                "month": row["month"],
                "total_followups": total,
                "completed_followups": completed,
                "completion_rate": round(rate, 2)
            })

        return {"followup_performance": data}

    finally:
        conn.close()


# ==========================================
# 8. MONTHLY CUSTOMER ENGAGEMENT
# ==========================================

def get_monthly_engagement():

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    try:
        result = conn.execute(
            """
            SELECT
                strftime('%Y-%m', activity_date) AS month,
                COUNT(DISTINCT customer_id) AS engaged_customers
            FROM (
                SELECT customer_id, call_date AS activity_date
                FROM calls
                UNION ALL
                SELECT customer_id, message_date AS activity_date
                FROM messages
            )
            GROUP BY month
            ORDER BY month
            """
        ).fetchall()

        return {
            "monthly_engagement": [dict(row) for row in result]
        }

    finally:
        conn.close()


# ==========================================
# 9. AI BUSINESS RECOMMENDATIONS
# ==========================================

def get_business_recommendations():

    analytics = get_analytics()

    recommendations = []

    conversion_rate = analytics["conversion_rate"]
    response_time = analytics["average_response_time_minutes"]
    followup_rate = analytics["followup_completion_rate"]
    reactivation_rate = analytics["reactivation_rate"]

    failure_reasons = analytics["failure_reasons"]

    if conversion_rate < 30:
        recommendations.append({
            "area": "Lead Conversion",
            "issue": "Low conversion rate",
            "recommendation": (
                "Improve lead qualification and sales follow-up."
            )
        })

    if response_time > 60:
        recommendations.append({
            "area": "Response Time",
            "issue": "High average response time",
            "recommendation": (
                "Respond to customer enquiries faster."
            )
        })

    if followup_rate < 70:
        recommendations.append({
            "area": "Follow-up",
            "issue": "Low follow-up completion rate",
            "recommendation": (
                "Complete pending customer follow-ups regularly."
            )
        })

    if reactivation_rate < 20:
        recommendations.append({
            "area": "Customer Reactivation",
            "issue": "Low customer reactivation rate",
            "recommendation": (
                "Run targeted campaigns to reconnect with inactive customers."
            )
        })

    for reason in failure_reasons:

        if reason["failure_reason"] == "High Price":
            recommendations.append({
                "area": "Pricing",
                "issue": "Price-related conversion failures",
                "recommendation": (
                    "Review pricing and offer suitable plans."
                ),
                "affected_leads": reason["total"]
            })

        elif reason["failure_reason"] == "Late Response":
            recommendations.append({
                "area": "Customer Service",
                "issue": "Late response failures",
                "recommendation": (
                    "Improve customer response speed."
                ),
                "affected_leads": reason["total"]
            })

        elif reason["failure_reason"] == "No Follow-up":
            recommendations.append({
                "area": "Follow-up",
                "issue": "Missed follow-ups",
                "recommendation": (
                    "Ensure regular follow-up with leads."
                ),
                "affected_leads": reason["total"]
            })

    if not recommendations:
        recommendations.append({
            "area": "Overall Performance",
            "issue": "No major issues detected",
            "recommendation": (
                "Continue monitoring business performance."
            )
        })

    return {
        "message": "Business recommendations generated successfully",
        "supporting_metrics": {
            "conversion_rate": conversion_rate,
            "average_response_time_minutes": response_time,
            "followup_completion_rate": followup_rate,
            "reactivation_rate": reactivation_rate,
            "failure_reasons": failure_reasons
        },
        "recommendations": recommendations
    }

