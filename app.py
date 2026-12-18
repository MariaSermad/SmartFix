import streamlit as st
from dotenv import load_dotenv
from database import initialize_database, create_default_admin
from styles import apply_styles
from auth import logout

load_dotenv()
st.set_page_config(page_title="FixBridge AI", page_icon="🔧", layout="wide")
initialize_database()
create_default_admin()
apply_styles()

def landing():
    st.markdown("""<div class='hero'><div class='kicker'>SMARTER REPAIRS. FAIRER DECISIONS.</div><h1>FixBridge <span>AI</span></h1><p>Understand the problem before you pay for the repair.</p><small>AI-guided troubleshooting · Transparent repair choices · Warranty awareness</small></div>""", unsafe_allow_html=True)
    st.markdown("<h3>How would you like to continue?</h3>", unsafe_allow_html=True)
    role = st.radio("Account type", ["Customer", "Technician", "Admin"], horizontal=True, label_visibility="collapsed")
    if role == "Customer":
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
        st.markdown("## 🔧 FixBridge AI")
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
