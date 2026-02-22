import streamlit as st
from utils.api import scan_product

col1, col2 = st.columns([8,1])

with col2:
    if st.button("Logout"):
        st.session_state.clear()
        st.switch_page("app.py")

st.title("🔍 Product Safety Scanner")

url = st.text_input("Paste product link")

if st.button("Scan Product"):
    with st.spinner("Analyzing product..."):
        response = scan_product(st.session_state.token, url)

        if response.status_code == 200:
            data = response.json()

            st.subheader(data["product_title"])

            score = data["risk_score"]

            if score == 0:
                st.success(data["assessment"])
            elif score <= 40:
                st.warning(data["assessment"])
            else:
                st.error(data["assessment"])