import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

import streamlit as st
from utils.api import get_stats

BASE_URL = "http://127.0.0.1:8000"

col1, col2 = st.columns([8,1])

with col2:
    if st.button("Logout"):
        st.session_state.clear()
        st.switch_page("app.py")

st.title("📊 Statistics")

if "token" not in st.session_state or not st.session_state.token:
    st.warning("Please login first")
    st.stop()

response = get_stats(st.session_state.token)

if response.status_code == 200:
    stats = response.json()

    col1, col2 = st.columns(2)

    col1.metric("Total Scans", stats["total_scans"])
    col2.metric("Safe Products", stats["safe_products"])

    col1.metric("Risky Products", stats["risky_products"])
    col2.metric("Average Risk", stats["average_risk_score"])

else:
    st.error("Could not load stats")
