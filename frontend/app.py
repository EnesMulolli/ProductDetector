import streamlit as st
from utils.api import login, register

st.set_page_config(
    page_title="Product Detector",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ Product Risk Scanner")

# ---------------- SESSION ----------------
if "token" not in st.session_state:
    st.session_state.token = None

if "role" not in st.session_state:
    st.session_state.role = None

if "auth_mode" not in st.session_state:
    st.session_state.auth_mode = "login"


# ---------------- AUTH SCREEN ----------------
if st.session_state.token is None:

    col1, col2 = st.columns(2)

    with col1:
        if st.button("🔐 Login"):
            st.session_state.auth_mode = "login"

    with col2:
        if st.button("📝 Register"):
            st.session_state.auth_mode = "register"

    st.divider()

    # ---------- LOGIN ----------
    if st.session_state.auth_mode == "login":

        st.subheader("Login")

        email = st.text_input("Email")
        password = st.text_input("Password", type="password")

        if st.button("Login Now"):

            response = login(email, password)

            if response.status_code == 200:
                data = response.json()

                st.session_state.token = data["access_token"]
                st.session_state.role = data.get("role", "user")

                st.success("Logged in ✅")
                st.rerun()
            else:
                st.error(response.text)

    # ---------- REGISTER ----------
    else:
        st.subheader("Create Account")

        name = st.text_input("Name")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")

        if st.button("Register Now"):

            response = register(name, email, password)

            if response.status_code == 200:
                st.success("Account created ✅ Logging you in...")

                # auto login
                login_response = login(email, password)

                if login_response.status_code == 200:
                    data = login_response.json()

                    st.session_state.token = data["access_token"]
                    st.session_state.role = data.get("role", "user")

                    st.rerun()
                else:
                    st.warning("Account created, please login manually.")


# ---------------- LOGGED IN ----------------
else:
    st.success("You are logged in ✅")
    st.write(f"Role: **{st.session_state.role}**")
    st.write("Use the sidebar to navigate.")

    if st.button("Logout"):
        st.session_state.clear()
        st.rerun()