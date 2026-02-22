import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import pandas as pd
from utils.api import (
    get_admin_stats,
    get_all_scans,
    get_users,
    update_user_role,
    delete_user,
    update_user
)

# ---------------- ACCESS CHECK ----------------
if "token" not in st.session_state or not st.session_state.token:
    st.warning("Please login first")
    st.stop()

if st.session_state.get("role") != "admin":
    st.error("Admin access required")
    st.stop()

# ---------------- LOGOUT ----------------
col1, col2 = st.columns([8, 1])
with col2:
    if st.button("Logout"):
        st.session_state.clear()
        st.switch_page("app.py")

st.title("🧑‍💼 Admin Dashboard")

stats_response = get_admin_stats(st.session_state.token)

if stats_response.status_code == 200:
    stats = stats_response.json()

    c1, c2, c3 = st.columns(3)

    c1.metric("👥 Total Users", stats["total_users"])
    c2.metric("📦 Total Scans", stats["total_scans"])
    c3.metric("⚠️ Avg Risk Score", stats["average_risk_score"])

else:
    st.error(stats_response.text)

st.divider()


st.header("👥 Users Management")

users_response = get_users(st.session_state.token)

if users_response.status_code == 200:

    users = users_response.json()["users"]
    original_df = pd.DataFrame(users)[["id", "name", "email", "role"]]

    edited_df = st.data_editor(
        original_df,
        use_container_width=True,
        key="users_editor"
    )

    st.divider()

    if st.button("💾 Save Changes"):

        changes_made = False

        for i in range(len(original_df)):

            old = original_df.iloc[i]
            new = edited_df.iloc[i]

            # -------- INFO CHANGED --------
            if old["name"] != new["name"] or old["email"] != new["email"]:
                update_user(
                    st.session_state.token,
                    int(new["id"]),
                    new["name"],
                    new["email"]
                )
                changes_made = True

            # -------- ROLE CHANGED --------
            if old["role"] != new["role"]:
                update_user_role(
                    st.session_state.token,
                    int(new["id"]),
                    new["role"]
                )
                changes_made = True

        if changes_made:
            st.success("Users updated successfully ✅")
            st.rerun()
        else:
            st.info("No changes detected")

    st.divider()

    delete_id = st.number_input("User ID to delete", min_value=1, step=1)

    if st.button("🗑 Delete User"):
        delete_user(st.session_state.token, delete_id)
        st.warning("User deleted")
        st.rerun()

else:
    st.error(users_response.text)


st.divider()

# =====================================================
# 📦 SCAN ANALYTICS
# =====================================================
st.subheader("📦 Scan Analytics")

scans_response = get_all_scans(st.session_state.token)

if scans_response.status_code == 200:
    scans = scans_response.json()["scans"]

    df_scans = pd.DataFrame(scans)

    st.dataframe(
        df_scans[
            ["user_email", "product_title", "risk_score", "created_at"]
        ],
        use_container_width=True
    )

    st.markdown("### Risk Score Distribution")
    st.bar_chart(df_scans["risk_score"])

else:
    st.error(scans_response.text)
