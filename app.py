import streamlit as st
from dotenv import load_dotenv
from database import initialize_database, create_default_admin
from styles import apply_styles
from auth import logout

load_dotenv()
st.set_page_config(page_title="SmartFix | Smart Repair & Maintenance Marketplace", page_icon="🔧", layout="wide")
initialize_database()
create_default_admin()
apply_styles()


def landing():
    st.markdown(
        """
        <section class="smartfix-hero">
          <div class="hero-kicker">SMART REPAIR · TRUSTED PROFESSIONALS · BETTER DECISIONS</div>
          <div class="hero-brand">🔧 Smart<span>Fix</span></div>
          <h1>Smart Repair &amp; Maintenance Marketplace</h1>
          <p>Understand the problem before you pay for the repair.</p>
          <div class="hero-pills"><span>AI-guided support</span><span>Verified technicians</span><span>Warranty awareness</span></div>
        </section>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("### Welcome to SmartFix")
    st.write("Choose how you want to continue.")
    role = st.radio(
        "Choose your portal",
        ["User / Customer", "Technician", "Admin"],
        horizontal=True,
        label_visibility="collapsed",
    )
    st.markdown('<div class="portal-hint">Your account type determines the tools and workspace you can access.</div>', unsafe_allow_html=True)
    if role == "User / Customer":
        from customer import render_auth
        render_auth()
    elif role == "Technician":
        from technician import render_auth
        render_auth()
    else:
        from admin import render_auth
        render_auth()


def main():
    user = st.session_state.get("user")
    if not user:
        landing()
        return

    with st.sidebar:
        st.markdown("# 🔧 SmartFix")
        st.caption("Smart Repair & Maintenance Marketplace")
        st.divider()
        st.write(f"**{user['full_name']}**")
        st.caption(f"{user['role'].title()} account")
        if st.button("Sign out", use_container_width=True):
            logout()
            st.rerun()

    if user["role"] == "customer":
        from customer import render_dashboard
        render_dashboard(user)
    elif user["role"] == "technician":
        from technician import render_dashboard
        render_dashboard(user)
    elif user["role"] == "admin":
        from admin import render_dashboard
        render_dashboard(user)


if __name__ == "__main__":
    main()
