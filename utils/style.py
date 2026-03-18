# utils/style.py
import streamlit as st

def apply_global_styles():
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:ital,wght@0,300;0,400;0,500;1,400&display=swap');

        /* Global */
        .stApp {
            background-color: #fafafa;
        }
        h1, h2, h3 {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            font-weight: 400;
            color: #1e1e1e;
        }
        .st-emotion-cache-18ni7ap {
            background-color: #ffffff;
            border: 1px solid #eaeef2;
            border-radius: 12px;
            padding: 1.5rem;
            box-shadow: 0 2px 8px rgba(0,0,0,0.02);
        }

        /* Metric cards */
        .metric-card {
            background-color: white;
            border: 1px solid #eaeef2;
            border-radius: 16px;
            padding: 1.2rem 1rem;
            text-align: center;
            box-shadow: 0 2px 4px rgba(0,0,0,0.02);
        }
        .small-label {
            font-size: 0.8rem;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            color: #6b7280;
            margin-bottom: 0.4rem;
        }
        .big-value {
            font-size: 2.2rem;
            font-weight: 300;
            color: #111827;
            line-height: 1.2;
        }

        /* Hero card */
        .hero-card {
            background: white;
            border: 1px solid #eaeef2;
            border-radius: 20px;
            padding: 2rem 2rem;
            margin-bottom: 2rem;
        }
        .hero-card h1 {
            font-size: 2.2rem;
            font-weight: 300;
            color: #111827;
        }
        .hero-card p {
            color: #5f6b7a !important;
            font-size: 1rem;
        }

        /* Section cards */
        .section-card {
            background: white;
            border: 1px solid #eaeef2;
            border-radius: 20px;
            padding: 1.5rem 1.8rem;
            margin: 1.5rem 0;
        }

        /* Dataframes */
        .stDataFrame {
            border: none;
            font-size: 0.9rem;
        }
        .stDataFrame thead tr th {
            background-color: #f9fafb;
            font-weight: 500;
            color: #374151;
        }

        /* Sidebar */
        section[data-testid="stSidebar"] {
            background-color: #ffffff;
            border-right: 1px solid #eaeef2;
        }
        .st-emotion-cache-1v0mbdj {
            background-color: #fafafa;
        }

        /* Form inputs */
        .stSelectbox, .stNumberInput, .stSlider, .stTextInput {
            background-color: white;
            border-radius: 8px;
            border: 1px solid #eaeef2;
            padding: 2px 8px;
        }
        .stButton > button {
            background: white;
            border: 1px solid #eaeef2;
            border-radius: 40px;
            color: #111827;
            font-weight: 400;
            padding: 0.5rem 1.5rem;
            transition: all 0.2s;
        }
        .stButton > button:hover {
            border-color: #2563eb;
            color: #2563eb;
            box-shadow: 0 2px 8px rgba(37,99,235,0.1);
        }

        /* Metrics (for prediction results) */
        .stMetric {
            background: white;
            border: 1px solid #eaeef2;
            border-radius: 16px;
            padding: 1rem;
        }
        .stMetric label {
            color: #6b7280;
            font-size: 0.8rem;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        .stMetric .metric-value {
            font-size: 2rem;
            font-weight: 300;
            color: #111827;
        }
        </style>
    """, unsafe_allow_html=True)