
from server.analytics import (
    get_analytics,
    get_monthly_analytics,
    get_monthly_conversion_analytics,
    get_monthly_conversion_rate,
    get_followup_performance,
    get_monthly_engagement,
    get_business_recommendations
)

from server.customer_segmentation import segment_customer
from server.sentiment_analysis import analyze_sentiment
from server.intent_detection import detect_intent
from server.conversation_summary import summarize_conversations
from server.chatbot import answer_question
from server.lead_prediction import predict_lead
from server.churn_prediction import predict_churn

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from pathlib import Path
import sqlite3
import uuid
from datetime import datetime


app = FastAPI(
    title="Customer Engagement Analytics API",
    description="AI Powered Customer Engagement Analytics Platform",
    version="2.2"
)


# DATABASE PATH
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "customer_engagement.db"


# DATABASE CONNECTION
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# HOME API
@app.get("/")
def home():
    return {
        "message": "Customer Engagement API is running!",
        "status": "Success",
        "version": "2.2"
    }


# CUSTOMERS API
@app.get("/customers")
def get_customers():
    conn = get_connection()
    try:
        data = conn.execute("SELECT * FROM customers").fetchall()
        return [dict(row) for row in data]
    finally:
        conn.close()


# LEADS API
@app.get("/leads")
def get_leads():
    conn = get_connection()
    try:
        data = conn.execute("SELECT * FROM leads").fetchall()
        return [dict(row) for row in data]
    finally:
        conn.close()


# =====================================
# VOICE CALL DATA COLLECTION APIs
# =====================================

# GET ALL CALLS
@app.get("/calls")
def get_calls():
    conn = get_connection()
    try:
        data = conn.execute("SELECT * FROM calls").fetchall()
        return [dict(row) for row in data]
    finally:
        conn.close()


# CALL INPUT MODEL
class CallInput(BaseModel):
    customer_id: str
    duration_minutes: int
    sentiment: str = "Neutral"


# ADD NEW CALL
@app.post("/calls")
def add_call(call: CallInput):
    conn = get_connection()

    try:
        customer = conn.execute(
            "SELECT customer_id FROM customers WHERE customer_id = ?",
            (call.customer_id,)
        ).fetchone()

        if not customer:
            raise HTTPException(
                status_code=404,
                detail="Customer not found"
            )

        if call.duration_minutes < 0:
            raise HTTPException(
                status_code=400,
                detail="Duration cannot be negative"
            )

        call_id = str(uuid.uuid4())

        conn.execute("""
            INSERT INTO calls (
                call_id,
                customer_id,
                duration_minutes,
                call_date,
                sentiment
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            call_id,
            call.customer_id,
            call.duration_minutes,
            datetime.now().isoformat(),
            call.sentiment
        ))

        conn.commit()

        return {
            "message": "Voice call data saved successfully",
            "call_id": call_id,
            "customer_id": call.customer_id,
            "duration_minutes": call.duration_minutes,
            "sentiment": call.sentiment
        }

    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
    finally:
        conn.close()


# =====================================
# WHATSAPP / MESSAGE DATA COLLECTION
# =====================================

# GET ALL MESSAGES
@app.get("/messages")
def get_messages():
    conn = get_connection()
    try:
        data = conn.execute("SELECT * FROM messages").fetchall()
        return [dict(row) for row in data]
    finally:
        conn.close()


# MESSAGE INPUT
class MessageInput(BaseModel):
    customer_id: str
    channel: str
    message_text: str


# ADD MESSAGE + SENTIMENT + INTENT
@app.post("/messages")
def add_message(message: MessageInput):
    conn = get_connection()

    try:
        customer = conn.execute(
            "SELECT customer_id FROM customers WHERE customer_id = ?",
            (message.customer_id,)
        ).fetchone()

        if not customer:
            raise HTTPException(
                status_code=404,
                detail="Customer not found"
            )

        if not message.message_text.strip():
            raise HTTPException(
                status_code=400,
                detail="Message text cannot be empty"
            )

        message_id = str(uuid.uuid4())

        sentiment_result = analyze_sentiment(message.message_text)
        intent_result = detect_intent(message.message_text)

        conn.execute("""
            INSERT INTO messages (
                message_id,
                customer_id,
                channel,
                message_text,
                sentiment,
                message_date,
                intent
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            message_id,
            message.customer_id,
            message.channel,
            message.message_text,
            sentiment_result["sentiment"],
            datetime.now().isoformat(),
            intent_result
        ))

        conn.commit()

        return {
            "message": "Customer message saved successfully",
            "message_id": message_id,
            "sentiment": sentiment_result["sentiment"],
            "sentiment_score": sentiment_result["score"],
            "intent": intent_result
        }

    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()


# LEAD RESPONSE TIME ANALYTICS
@app.get("/analytics/lead-response-time")
def lead_response_time():
    conn = get_connection()
    try:
        data = conn.execute("""
            SELECT
                COUNT(*) AS total_leads,
                COUNT(response_time_minutes) AS responded_leads,
                ROUND(AVG(response_time_minutes), 2) AS average_response_time,
                MIN(response_time_minutes) AS fastest_response,
                MAX(response_time_minutes) AS slowest_response
            FROM leads
        """).fetchone()

        return dict(data)
    finally:
        conn.close()


# ANALYTICS SUMMARY
@app.get("/analytics/summary")
def analytics_summary():
    conn = get_connection()
    try:
        total_leads = conn.execute(
            "SELECT COUNT(*) FROM leads"
        ).fetchone()[0]

        total_customers = conn.execute(
            "SELECT COUNT(*) FROM customers"
        ).fetchone()[0]

        total_calls = conn.execute(
            "SELECT COUNT(*) FROM calls"
        ).fetchone()[0]

        total_messages = conn.execute(
            "SELECT COUNT(*) FROM messages"
        ).fetchone()[0]

        converted = conn.execute("""
            SELECT COUNT(*) FROM leads
            WHERE LOWER(TRIM(status)) = 'converted'
        """).fetchone()[0]

        conversion_rate = (
            converted / total_leads * 100
            if total_leads > 0 else 0
        )

        return {
            "total_customers": total_customers,
            "total_leads": total_leads,
            "total_calls": total_calls,
            "total_messages": total_messages,
            "converted_leads": converted,
            "conversion_rate": round(conversion_rate, 2)
        }
    finally:
        conn.close()


# DETAILED ANALYTICS
@app.get("/analytics/detailed")
def detailed_analytics():
    try:
        return get_analytics()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# MONTHLY LEADS
@app.get("/analytics/monthly-leads")
def monthly_leads_analytics():
    try:
        return get_monthly_analytics()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# MONTHLY CONVERSIONS
@app.get("/analytics/monthly-conversions")
def monthly_conversions_analytics():
    try:
        return get_monthly_conversion_analytics()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# CONVERSION RATE
@app.get("/analytics/conversion-rate")
def conversion_rate_analytics():
    try:
        return get_monthly_conversion_rate()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# FOLLOWUP PERFORMANCE
@app.get("/analytics/followups")
def followup_analytics():
    try:
        return get_followup_performance()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# MONTHLY ENGAGEMENT
@app.get("/analytics/monthly-engagement")
def monthly_engagement_analytics():
    try:
        return get_monthly_engagement()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# SENTIMENT ANALYSIS
@app.post("/analytics/sentiment/analyze")
def analyze_all_message_sentiments():
    conn = get_connection()

    try:
        messages = conn.execute(
            "SELECT message_id, message_text FROM messages"
        ).fetchall()

        for message in messages:
            result = analyze_sentiment(message["message_text"])

            conn.execute("""
                UPDATE messages
                SET sentiment = ?
                WHERE message_id = ?
            """, (
                result["sentiment"],
                message["message_id"]
            ))

        conn.commit()

        return {
            "message": "Sentiment analysis completed successfully",
            "analyzed_messages": len(messages)
        }

    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()


# SENTIMENT SUMMARY
@app.get("/analytics/sentiment/summary")
def sentiment_summary():
    conn = get_connection()

    try:
        data = conn.execute("""
            SELECT sentiment, COUNT(*) AS total
            FROM messages
            GROUP BY sentiment
        """).fetchall()

        return {
            "sentiment_summary": [dict(row) for row in data]
        }
    finally:
        conn.close()


# INTENT ANALYSIS
@app.post("/analytics/intent/analyze")
def analyze_all_message_intents():
    conn = get_connection()

    try:
        messages = conn.execute(
            "SELECT message_id, message_text FROM messages"
        ).fetchall()

        for message in messages:
            result = detect_intent(message["message_text"])

            conn.execute("""
                UPDATE messages
                SET intent = ?
                WHERE message_id = ?
            """, (
                result,
                message["message_id"]
            ))

        conn.commit()

        return {
            "message": "Intent analysis completed successfully",
            "analyzed_messages": len(messages)
        }

    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()


# INTENT SUMMARY
@app.get("/analytics/intent/summary")
def intent_summary():
    conn = get_connection()

    try:
        data = conn.execute("""
            SELECT intent, COUNT(*) AS total
            FROM messages
            GROUP BY intent
            ORDER BY total DESC
        """).fetchall()

        return {
            "intent_summary": [dict(row) for row in data]
        }
    finally:
        conn.close()


# ADVANCED CUSTOMER-WISE CONVERSATION SUMMARY
def generate_conversation_summaries():

    conn = get_connection()

    try:
        messages = conn.execute("""
            SELECT
                customer_id,
                message_text,
                message_date
            FROM messages
            WHERE message_text IS NOT NULL
              AND TRIM(message_text) != ''
            ORDER BY customer_id, message_date
        """).fetchall()

        customer_conversations = {}

        for msg in messages:

            customer_id = msg["customer_id"]

            if customer_id not in customer_conversations:
                customer_conversations[customer_id] = {
                    "messages": [],
                    "dates": []
                }

            customer_conversations[customer_id]["messages"].append(
                msg["message_text"]
            )

            customer_conversations[customer_id]["dates"].append(
                msg["message_date"]
            )

        results = []

        customer_items = list(customer_conversations.items())

        batch_size = 20

        for start in range(0, len(customer_items), batch_size):

            batch = customer_items[start:start + batch_size]

            conversations = []

            for customer_id, conversation in batch:

                conversations.append({
                    "customer_id": customer_id,
                    "conversation": " ".join(
                        conversation["messages"]
                    )
                })

            summaries = summarize_conversations(conversations)

            for customer_id, conversation in batch:

                results.append({
                    "customer_id": customer_id,
                    "total_messages": len(conversation["messages"]),
                    "first_message_date": conversation["dates"][0],
                    "last_message_date": conversation["dates"][-1],
                    "summary": summaries.get(
                        customer_id,
                        "Summary not generated"
                    )
                })

        return {
            "message": "Conversation summaries generated successfully",
            "total_customers": len(results),
            "total_messages": len(messages),
            "api_batches": (
                len(customer_items) + batch_size - 1
            ) // batch_size,
            "summaries": results
        }

    finally:
        conn.close()


# POST CONVERSATION SUMMARY
@app.post("/analytics/conversation-summary")
def conversation_summary():
    try:
        return generate_conversation_summaries()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# GET CONVERSATION SUMMARY
@app.get("/analytics/conversation-summary")
def get_conversation_summary():
    try:
        return generate_conversation_summaries()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# CUSTOMER SEGMENTATION
@app.get("/analytics/customer-segmentation")
def customer_segmentation():
    conn = get_connection()

    try:
        rows = conn.execute("""
            SELECT customer_id, COUNT(*) AS total_messages
            FROM messages
            GROUP BY customer_id
        """).fetchall()

        results = []

        for row in rows:
            results.append({
                "customer_id": row["customer_id"],
                "total_messages": row["total_messages"],
                "segment": segment_customer(row["total_messages"])
            })

        return {
            "message": "Customer segmentation completed",
            "total_customers": len(results),
            "segments": results
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()


# BUSINESS RECOMMENDATIONS
@app.get("/analytics/business-recommendations")
def business_recommendations():
    try:
        return get_business_recommendations()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# CHATBOT REQUEST MODEL
class ChatbotRequest(BaseModel):
    question: str


# AI CHATBOT API
@app.post("/chatbot/ask")
def chatbot_ask(request: ChatbotRequest):
    try:
        if not request.question.strip():
            raise HTTPException(
                status_code=400,
                detail="Question cannot be empty"
            )

        answer = answer_question(request.question)

        return {
            "message": "Chatbot response generated successfully",
            "question": request.question,
            "answer": answer
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# LEAD PREDICTION
class LeadPredictionRequest(BaseModel):
    channel: str
    response_time_minutes: int


@app.post("/analytics/lead-prediction")
def lead_prediction(request: LeadPredictionRequest):
    try:
        if request.response_time_minutes < 0:
            raise HTTPException(
                status_code=400,
                detail="Response time cannot be negative"
            )

        result = predict_lead(
            request.channel,
            request.response_time_minutes
        )

        return {
            "message": "Lead prediction completed successfully",
            "result": result
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# CHURN PREDICTION
@app.post("/analytics/churn-prediction")
def churn_prediction_api(data: dict):
    try:
        total_calls = int(data.get("total_calls", 0))
        total_messages = int(data.get("total_messages", 0))
        days_inactive = int(data.get("days_inactive", 0))

        if min(total_calls, total_messages, days_inactive) < 0:
            raise HTTPException(
                status_code=400,
                detail="Input values cannot be negative"
            )

        result = predict_churn(
            total_calls,
            total_messages,
            days_inactive
        )

        return {
            "message": "Churn prediction completed successfully",
            "result": result
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
