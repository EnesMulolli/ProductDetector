import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

import streamlit as st
from utils.api import get_history

BASE_URL = "http://127.0.0.1:8000"

col1, col2 = st.columns([8, 1])
with col2:
    if st.button("Logout"):
        st.session_state.clear()
        st.switch_page("app.py")

st.title("📜 Scan History")

if "token" not in st.session_state or not st.session_state.token:
    st.warning("Please login first")
    st.stop()


def get_assessment(score):
    if score == 0:
        return "✅ No risk found — product appears safe to buy"
    elif score <= 40:
        return "🟢 Low risk — check reviews before buying"
    elif score <= 70:
        return "🟠 Medium risk — proceed carefully"
    else:
        return "🔴 High risk detected — avoid purchasing"


response = get_history(st.session_state.token)

if response.status_code == 200:
    history = response.json()["history"]

    if not history:
        st.info("No scans found yet.")
    else:
        for item in history:
            st.divider()
            st.write("📦 Product:", item["product_title"])
            st.write("⚠️ Risk Score:", item["risk_score"])
            st.write("ℹ️ Assessment:", get_assessment(item["risk_score"]))
            st.write("📅 Date:", item["created_at"])

else:
    st.error("Could not load history")
    st.write(response.text)