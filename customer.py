import streamlit as st
from auth import authenticate,hash_password,start_session,require_role
from database import create_customer,get_user_by_email

def render_auth():
    st.subheader("Customer account")
    login,signup=st.tabs(["Sign in","Create account"])
    with login:
        with st.form("customer_login"):
            email=st.text_input("Email address")
            pw=st.text_input("Password",type="password")
            go=st.form_submit_button("Sign in",use_container_width=True)
        if go:
            user=authenticate(email,pw,"customer")
            if user: start_session(user); st.rerun()
            else: st.error("Incorrect credentials or account type.")
    with signup:
        with st.form("customer_signup"):
            name=st.text_input("Full name")
            email=st.text_input("Email",key="cu_email")
            pw=st.text_input("Create password",type="password",key="cu_pw")
            confirm=st.text_input("Confirm password",type="password")
            ok=st.checkbox("I confirm my details are accurate.")
            go=st.form_submit_button("Create customer account",use_container_width=True)
        if go:
            if not name.strip() or not email.strip() or not pw: st.error("Complete all fields.")
            elif "@" not in email or len(pw)<8: st.error("Enter a valid email and password of at least 8 characters.")
            elif pw!=confirm: st.error("Passwords do not match.")
            elif not ok: st.error("Please confirm your details.")
            elif get_user_by_email(email): st.error("Email already registered.")
            else:
                try: create_customer(name.strip(),email.strip(),hash_password(pw)); st.success("Account created. Sign in to continue.")
                except Exception: st.error("Could not create account.")

def render_dashboard(user):
    require_role(user,"customer")
    st.title(f"Welcome, {user['full_name'].split()[0]} 👋")
    st.caption("Your repair journey starts with understanding the problem.")
    a,b,c=st.columns(3); a.metric("My assets","0"); b.metric("Open repair requests","0"); c.metric("Upcoming visits","0")
    x,y=st.columns(2)
    with x:
        with st.container(border=True):
            st.markdown("### 🧠 AI Repair Assistant")
            st.write("Describe a fault and receive guided troubleshooting.")
            st.info("AI diagnosis is the next development milestone.")
    with y:
        with st.container(border=True):
            st.markdown("### 🛡️ Warranty Protection")
            st.write("Upload a receipt or warranty card to review its terms.")
            st.info("Warranty analysis is planned for a later milestone.")
