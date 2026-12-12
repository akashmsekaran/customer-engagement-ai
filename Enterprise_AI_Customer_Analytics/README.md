# Enterprise AI Customer Analytics

## Project Overview
Enterprise AI Customer Analytics is an AI-powered customer engagement platform designed to analyze customer behavior, monitor engagement, and predict customer outcomes.

## Features
- Business Analytics Dashboard
- Customer Management
- Lead Management
- Call and Message Tracking
- Sentiment Analysis
- Intent Detection
- Customer Segmentation
- Conversation Summary
- AI Chatbot
- Lead Conversion Prediction
- Customer Churn Prediction

## Technologies Used
- Python
- FastAPI
- Streamlit
- SQLite
- Pandas
- Machine Learning / AI concepts

## Project Structure
```text
Enterprise_AI_Customer_Analytics/
│
├── server/
│   ├── main.py
│   ├── analytics.py
│   ├── sentiment_analysis.py
│   ├── intent_detection.py
│   ├── customer_segmentation.py
│   ├── lead_prediction.py
│   ├── churn_prediction.py
│   └── chatbot.py
│
├── dashboard/
│   └── app.py
│
├── database/
│
└── README.md
```

## How to Run

### 1. Install dependencies
```bash
py -3.12 -m pip install fastapi uvicorn streamlit pandas requests
```

### 2. Start Backend
```bash
py -3.12 -m uvicorn server.main:app --host 127.0.0.1 --port 8000
```

### 3. Start Dashboard
Open another terminal:
```bash
py -3.12 -m streamlit run dashboard/app.py
```

### 4. Open Application
Dashboard: http://localhost:8501

API Documentation: http://127.0.0.1:8000/docs

## Project Goal
To improve customer engagement, analyze customer interactions, identify customer behavior, and support business decision-making through analytics and prediction.

## Developed Using
Python | FastAPI | Streamlit | SQLite
