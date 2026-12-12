
import streamlit as st
import requests
import pandas as pd

API_URL = "http://127.0.0.1:8002"

st.set_page_config(
    page_title="Customer Engagement Analytics",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Customer Engagement Analytics Dashboard")
st.caption("AI-Powered Customer Engagement Platform")


# =====================================
# API GET FUNCTION
# =====================================

def get_data(endpoint):
    try:
        response = requests.get(
            f"{API_URL}{endpoint}",
            timeout=30
        )
        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException as e:
        st.error(f"API Error: {e}")
        return None


# =====================================
# SIDEBAR NAVIGATION
# =====================================

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select Module",
    [
        "Dashboard",
        "Conversation Summary",
        "Intent Analysis",
        "Voice Call Analytics",
        "Sentiment Analysis",
        "Customer Segmentation",
        "Lead Prediction",
        "Churn Prediction",
        "AI Chatbot"
    ]
)


# =====================================
# BUSINESS DASHBOARD
# =====================================

if page == "Dashboard":

    st.header("Business Overview")

    data = get_data("/analytics/summary")

    st.subheader("Lead Response Time Analytics")

    response_data = get_data(
        "/analytics/lead-response-time"
    )

    if response_data:

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Average Response Time",
            f'{response_data.get("average_response_time", 0)} min'
        )

        c2.metric(
            "Fastest Response",
            f'{response_data.get("fastest_response", 0)} min'
        )

        c3.metric(
            "Slowest Response",
            f'{response_data.get("slowest_response", 0)} min'
        )

    else:
        st.warning("Lead response data unavailable.")

    # BUSINESS SUMMARY

    if data:

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Customers", data.get("total_customers", 0))
        col2.metric("Total Leads", data.get("total_leads", 0))
        col3.metric("Total Calls", data.get("total_calls", 0))
        col4.metric("Total Messages", data.get("total_messages", 0))

        st.metric(
            "Conversion Rate",
            f'{data.get("conversion_rate", 0)}%'
        )

    else:
        st.error("Unable to connect to API.")

    # FOLLOW-UP ANALYTICS

    st.divider()
    st.subheader("Follow-up Performance Analytics")

    followup_data = get_data("/analytics/followups")

    if followup_data and followup_data.get("followup_performance"):

        followups = followup_data["followup_performance"]

        total_followups = sum(
            item.get("total_followups", 0)
            for item in followups
        )

        completed_followups = sum(
            item.get("completed_followups", 0)
            for item in followups
        )

        pending_followups = total_followups - completed_followups

        completion_rate = (
            completed_followups / total_followups * 100
            if total_followups > 0 else 0
        )

        f1, f2, f3, f4 = st.columns(4)

        f1.metric("Total Follow-ups", total_followups)
        f2.metric("Completed Follow-ups", completed_followups)
        f3.metric("Pending Follow-ups", pending_followups)
        f4.metric("Completion Rate", f"{completion_rate:.2f}%")

        st.subheader("Monthly Follow-up Performance")

        followup_df = pd.DataFrame(followups)

        if "month" in followup_df.columns:

            followup_df = followup_df.set_index("month")

            chart_columns = [
                col for col in [
                    "total_followups",
                    "completed_followups"
                ]
                if col in followup_df.columns
            ]

            if chart_columns:
                st.line_chart(followup_df[chart_columns])

        st.subheader("Monthly Follow-up Details")

        st.dataframe(
            pd.DataFrame(followups),
            use_container_width=True
        )

    else:
        st.warning("Follow-up analytics data unavailable.")

    # MONTHLY CUSTOMER ENGAGEMENT

    st.divider()
    st.subheader("📈 Monthly Customer Engagement Analytics")

    engagement_data = get_data(
        "/analytics/monthly-engagement"
    )

    if engagement_data and "monthly_engagement" in engagement_data:

        engagement = engagement_data["monthly_engagement"]

        df_engagement = pd.DataFrame(engagement)

        if not df_engagement.empty and "month" in df_engagement.columns:

            df_engagement = df_engagement.dropna(
                subset=["month"]
            )

            if not df_engagement.empty:

                latest_engaged = int(
                    df_engagement.iloc[-1].get("engaged_customers", 0)
                )

                st.metric(
                    "Latest Month Engaged Customers",
                    latest_engaged
                )

                st.subheader("Monthly Engagement Trend")

                engagement_chart = df_engagement.set_index("month")

                if "engaged_customers" in engagement_chart.columns:
                    st.line_chart(
                        engagement_chart[["engaged_customers"]]
                    )

                st.subheader("Monthly Engagement Details")

                st.dataframe(
                    df_engagement,
                    use_container_width=True
                )

            else:
                st.info("No valid engagement records available.")

        else:
            st.info("No monthly engagement data available.")

    else:
        st.warning("Unable to load engagement data.")

    # OVERALL ENGAGEMENT

    st.divider()
    st.subheader("Overall Customer Engagement")

    detailed_data = get_data("/analytics/detailed")

    if detailed_data:

        e1, e2 = st.columns(2)

        e1.metric(
            "Total Engaged Customers",
            detailed_data.get("engaged_customers", 0)
        )

        e2.metric(
            "Customer Engagement Rate",
            f'{detailed_data.get("customer_engagement_rate", 0)}%'
        )

    else:
        st.warning("Overall engagement data unavailable.")

    # AI BUSINESS RECOMMENDATIONS

    st.divider()
    st.subheader("💡 AI Business Recommendations")

    recommendation_data = get_data(
        "/analytics/business-recommendations"
    )

    if recommendation_data:

        metrics = recommendation_data.get(
            "supporting_metrics", {}
        )

        recommendations = recommendation_data.get(
            "recommendations", []
        )

        st.subheader("Supporting Business Metrics")

        r1, r2, r3 = st.columns(3)

        r1.metric(
            "Conversion Rate",
            f'{metrics.get("conversion_rate", 0)}%'
        )

        r2.metric(
            "Average Response Time",
            f'{metrics.get("average_response_time_minutes", 0)} min'
        )

        r3.metric(
            "Follow-up Completion Rate",
            f'{metrics.get("followup_completion_rate", 0)}%'
        )

        st.subheader("Recommended Business Improvements")

        if recommendations:

            for item in recommendations:

                with st.expander(
                    f'📌 {item.get("area", "Recommendation")} - {item.get("issue", "")}'
                ):

                    st.write(
                        "**Recommendation:**",
                        item.get("recommendation", "")
                    )

                    if "affected_leads" in item:
                        st.metric(
                            "Affected Leads",
                            item["affected_leads"]
                        )

        else:
            st.success("No business improvements required.")

        st.subheader("Failure Reasons")

        failure_reasons = metrics.get("failure_reasons", [])

        if failure_reasons:

            failure_df = pd.DataFrame(failure_reasons)

            if "failure_reason" in failure_df.columns and "total" in failure_df.columns:
                st.bar_chart(
                    failure_df.set_index("failure_reason")["total"]
                )

            st.dataframe(
                failure_df,
                use_container_width=True
            )

        else:
            st.info("No failure reasons available.")

    else:
        st.warning("Business recommendations unavailable.")


# =====================================
# CONVERSATION SUMMARY
# =====================================

elif page == "Conversation Summary":

    st.header("📝 AI Conversation Summary")

    st.write(
        "Generate AI-powered customer-wise conversation summaries."
    )

    if st.button("Generate Conversation Summaries"):

        try:

            with st.spinner("Generating conversation summaries..."):

                response = requests.post(
                    f"{API_URL}/analytics/conversation-summary",
                    timeout=300
                )

                response.raise_for_status()

                result = response.json()

            st.success(
                result.get(
                    "message",
                    "Conversation summaries generated successfully."
                )
            )

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Total Customers",
                result.get("total_customers", 0)
            )

            c2.metric(
                "Total Messages",
                result.get("total_messages", 0)
            )

            c3.metric(
                "API Batches",
                result.get("api_batches", 0)
            )

            st.divider()

            st.subheader("Customer-wise Conversation Summaries")

            summaries = result.get("summaries", [])

            if summaries:

                customer_ids = [
                    item.get("customer_id", "")
                    for item in summaries
                ]

                selected_customer = st.selectbox(
                    "Search Customer",
                    ["All Customers"] + customer_ids
                )

                filtered_summaries = (
                    summaries
                    if selected_customer == "All Customers"
                    else [
                        item for item in summaries
                        if item.get("customer_id") == selected_customer
                    ]
                )

                for item in filtered_summaries:

                    with st.expander(
                        f'👤 {item.get("customer_id", "Unknown")} | '
                        f'Messages: {item.get("total_messages", 0)}'
                    ):

                        st.write("### Conversation Summary")

                        st.write(
                            item.get("summary", "Summary not available")
                        )

                        st.divider()

                        d1, d2 = st.columns(2)

                        d1.write("**First Message Date**")
                        d1.write(item.get("first_message_date", "N/A"))

                        d2.write("**Last Message Date**")
                        d2.write(item.get("last_message_date", "N/A"))

            else:
                st.info("No conversation summaries available.")

        except requests.exceptions.Timeout:
            st.error("API took too long to respond. Please try again.")

        except requests.exceptions.RequestException as e:
            st.error(f"Conversation Summary API Error: {e}")

        except (ValueError, KeyError) as e:
            st.error(f"Invalid API response: {e}")


# =====================================
# INTENT ANALYSIS
# =====================================

elif page == "Intent Analysis":

    st.header("🎯 AI Customer Intent Analysis")

    st.write(
        "Identify what customers want from their messages "
        "using AI-powered intent detection."
    )

    st.info(
        "Click the button below to analyze customer messages."
    )

    if st.button("Analyze Customer Intents"):

        try:

            with st.spinner("Analyzing all customer messages..."):

                response = requests.post(
                    f"{API_URL}/analytics/intent/analyze",
                    timeout=120
                )

                response.raise_for_status()

                result = response.json()

            st.success(
                result.get(
                    "message",
                    "Intent analysis completed successfully."
                )
            )

            st.metric(
                "Messages Analyzed",
                result.get("analyzed_messages", 0)
            )

            st.divider()

            intent_data = get_data(
                "/analytics/intent/summary"
            )

            if intent_data:

                intents = intent_data.get("intent_summary", [])

                if intents:

                    df = pd.DataFrame(intents)

                    total_messages = int(df["total"].sum())

                    col1, col2 = st.columns(2)

                    col1.metric("Total Messages", total_messages)
                    col2.metric("Intent Categories", len(df))

                    st.subheader("Intent Distribution")

                    st.bar_chart(
                        df.set_index("intent")["total"]
                    )

                    st.subheader("Intent-wise Details")

                    st.dataframe(
                        df,
                        use_container_width=True
                    )

                else:
                    st.info("No intent data available.")

        except requests.exceptions.RequestException as e:
            st.error(f"Intent Analysis API Error: {e}")

        except Exception as e:
            st.error(f"Intent Analysis Error: {e}")


# =====================================
# VOICE CALL ANALYTICS
# =====================================

elif page == "Voice Call Analytics":

    st.header("📞 Voice Call Analytics")

    st.write(
        "Monitor customer voice calls, call duration "
        "and customer sentiment."
    )

    if st.button("Refresh Voice Call Data"):
        st.rerun()

    call_data = get_data("/calls")

    if call_data is not None:

        if isinstance(call_data, dict):

            calls = call_data.get(
                "calls",
                call_data.get("data", [])
            )

        else:
            calls = call_data

        if isinstance(calls, list) and calls:

            call_df = pd.DataFrame(calls)

            if "duration_minutes" in call_df.columns:

                durations = pd.to_numeric(
                    call_df["duration_minutes"],
                    errors="coerce"
                )

                avg_duration = durations.mean()

                if pd.isna(avg_duration):
                    avg_duration = 0

            else:
                avg_duration = 0

            if "sentiment" in call_df.columns:

                sentiment_counts = (
                    call_df["sentiment"]
                    .fillna("")
                    .astype(str)
                    .str.strip()
                    .str.lower()
                )

                positive = int(
                    (sentiment_counts == "positive").sum()
                )

                negative = int(
                    (sentiment_counts == "negative").sum()
                )

                neutral = int(
                    (sentiment_counts == "neutral").sum()
                )

            else:
                positive = negative = neutral = 0

            st.subheader("Voice Call Overview")

            c1, c2, c3, c4 = st.columns(4)

            c1.metric("Total Voice Calls", len(call_df))

            c2.metric(
                "Average Call Duration",
                f"{avg_duration:.2f} min"
            )

            c3.metric("Positive Calls", positive)

            c4.metric("Negative Calls", negative)

            st.metric("Neutral Calls", neutral)

            st.divider()

            st.subheader("📊 Voice Call Sentiment Distribution")

            sentiment_df = pd.DataFrame({
                "Sentiment": [
                    "Positive",
                    "Negative",
                    "Neutral"
                ],
                "Total": [
                    positive,
                    negative,
                    neutral
                ]
            })

            st.bar_chart(
                sentiment_df.set_index("Sentiment")
            )

            st.divider()

            st.subheader("📋 Customer-wise Voice Call Details")

            st.dataframe(
                call_df,
                use_container_width=True
            )

            # CUSTOMER FILTER

            if "customer_id" in call_df.columns:

                st.subheader("Search Customer Calls")

                customer_ids = sorted(
                    call_df["customer_id"]
                    .dropna()
                    .astype(str)
                    .unique()
                    .tolist()
                )

                selected_customer = st.selectbox(
                    "Select Customer",
                    ["All Customers"] + customer_ids
                )

                if selected_customer != "All Customers":

                    customer_calls = call_df[
                        call_df["customer_id"].astype(str)
                        == selected_customer
                    ]

                    st.dataframe(
                        customer_calls,
                        use_container_width=True
                    )

        elif isinstance(calls, list):
            st.info("No voice call records available.")

        else:
            st.error("Unexpected response format from Calls API.")

    else:
        st.warning(
            "Unable to fetch voice call data. "
            "Please check the API connection."
        )


# =====================================
# SENTIMENT ANALYSIS
# =====================================

elif page == "Sentiment Analysis":

    st.header("😊 Sentiment Analysis")

    data = get_data("/analytics/sentiment/summary")

    if data:

        sentiment_data = data.get("sentiment_summary", [])

        if sentiment_data:

            df = pd.DataFrame(sentiment_data)

            if "sentiment" in df.columns and "total" in df.columns:

                st.bar_chart(
                    df.set_index("sentiment")["total"]
                )

            st.dataframe(
                df,
                use_container_width=True
            )

        else:
            st.info("No sentiment data available.")

    else:
        st.error("Unable to fetch sentiment data.")


# =====================================
# CUSTOMER SEGMENTATION
# =====================================

elif page == "Customer Segmentation":

    st.header("👥 Customer Segmentation")

    data = get_data("/analytics/customer-segmentation")

    if data:

        st.metric(
            "Total Customers",
            data.get("total_customers", 0)
        )

        if data.get("segments"):

            df = pd.DataFrame(data["segments"])

            st.dataframe(
                df,
                use_container_width=True
            )

        else:
            st.info("No customer segments available.")

    else:
        st.error("Unable to fetch customer segmentation.")


# =====================================
# LEAD PREDICTION
# =====================================

elif page == "Lead Prediction":

    st.header("📈 Lead Conversion Prediction")

    channel = st.selectbox(
        "Communication Channel",
        ["Email", "Phone", "Website", "Social Media"]
    )

    response_time = st.number_input(
        "Response Time (Minutes)",
        min_value=0,
        value=30
    )

    if st.button("Predict Lead"):

        try:

            response = requests.post(
                f"{API_URL}/analytics/lead-prediction",
                json={
                    "channel": channel,
                    "response_time_minutes": response_time
                },
                timeout=30
            )

            response.raise_for_status()

            result = response.json().get("result", {})

            st.success("Lead Prediction Completed")

            st.json(result)

        except requests.exceptions.RequestException as e:
            st.error(f"Prediction failed: {e}")


# =====================================
# CHURN PREDICTION
# =====================================

elif page == "Churn Prediction":

    st.header("📉 Customer Churn Prediction")

    calls = st.number_input(
        "Total Calls",
        min_value=0,
        value=1
    )

    messages = st.number_input(
        "Total Messages",
        min_value=0,
        value=1
    )

    inactive = st.number_input(
        "Days Inactive",
        min_value=0,
        value=45
    )

    if st.button("Predict Churn"):

        try:

            response = requests.post(
                f"{API_URL}/analytics/churn-prediction",
                json={
                    "total_calls": calls,
                    "total_messages": messages,
                    "days_inactive": inactive
                },
                timeout=30
            )

            response.raise_for_status()

            result = response.json().get("result", {})

            st.success("Churn Prediction Completed")

            st.json(result)

        except requests.exceptions.RequestException as e:
            st.error(f"Prediction failed: {e}")


# =====================================
# AI CHATBOT
# =====================================

elif page == "AI Chatbot":

    st.header("🤖 AI Customer Analytics Chatbot")

    st.write(
        "Ask questions about customers, leads, "
        "conversion rate and customer sentiments."
    )

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    for chat in st.session_state.chat_history:

        with st.chat_message(chat["role"]):
            st.write(chat["content"])

    question = st.chat_input(
        "Ask your question here..."
    )

    if question:

        st.session_state.chat_history.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.write(question)

        try:

            response = requests.post(
                f"{API_URL}/chatbot/ask",
                json={"question": question},
                timeout=60
            )

            response.raise_for_status()

            answer = response.json()["answer"]

            st.session_state.chat_history.append({
                "role": "assistant",
                "content": answer
            })

            with st.chat_message("assistant"):
                st.write(answer)

        except requests.exceptions.RequestException as e:
            st.error(f"Chatbot error: {e}")

    if st.button("Clear Chat"):

        st.session_state.chat_history = []

        st.rerun()


# =====================================
# SIDEBAR FOOTER
# =====================================

st.sidebar.success("Customer Analytics System")
