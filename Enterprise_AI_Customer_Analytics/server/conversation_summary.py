
import os
import json
from dotenv import load_dotenv
from groq import Groq

load_dotenv()


def summarize_conversations(conversations):

    if not conversations:
        return {}

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        return {
            item["customer_id"]: "Groq API key not configured"
            for item in conversations
        }

    try:
        client = Groq(
            api_key=api_key,
            timeout=60.0,
            max_retries=1
        )

        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "system",
                    "content": """
You are an AI customer conversation analyst.

Analyze each customer separately.

Return ONLY valid JSON in this format:
{
  "summaries": [
    {
      "customer_id": "C001",
      "summary": "Conversation Summary: ... Customer Needs: ... Sentiment: ... Key Issues: ... Purchase Interest: ... Recommended Next Action: ... Follow-up Suggestions: ..."
    }
  ]
}

Do not mix customer conversations.
Include every customer ID exactly once.
Keep summaries short and professional.
"""
                },
                {
                    "role": "user",
                    "content": json.dumps(conversations)
                }
            ],
            temperature=0.3,
            max_tokens=4000,
            response_format={"type": "json_object"}
        )

        result = json.loads(
            response.choices[0].message.content
        )

        return {
            item["customer_id"]: item["summary"]
            for item in result.get("summaries", [])
        }

    except Exception as e:
        error = f"LLM summarization failed: {str(e)}"

        return {
            item["customer_id"]: error
            for item in conversations
        }
