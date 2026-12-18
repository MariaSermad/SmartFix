import streamlit as st
from pathlib import Path
from auth import authenticate,hash_password,start_session,require_role,save_verification_document
from database import create_technician,get_user_by_email,get_technician_profile

CATEGORIES=["Cars","Motorcycles / Bikes","Washing machines","Refrigerators","Air conditioners","Electronics","Generators / Pumps"]

def render_auth():
    st.subheader("SmartFix Technician Portal")
    login,register=st.tabs(["Sign in","Technician registration"])
    with login:
        with st.form("tech_login"):
            email=st.text_input("Email",key="tl_email")
            pw=st.text_input("Password",type="password",key="tl_pw")
            go=st.form_submit_button("Sign in",use_container_width=True)
        if go:
            user=authenticate(email,pw,"technician")
            if user: start_session(user); st.rerun()
            else: st.error("Incorrect credentials or account type.")
    with register:
        st.warning("New technician accounts remain pending until reviewed by an administrator.")
        with st.form("tech_register"):
            name=st.text_input("Full name")
            email=st.text_input("Email",key="tr_email")
            pw=st.text_input("Create password",type="password",key="tr_pw")
            confirm=st.text_input("Confirm password",type="password")
            phone=st.text_input("Phone number")
            city=st.selectbox("City",["Rawalpindi","Islamabad","Other"])
            area=st.text_input("Areas you serve",placeholder="e.g. Saddar, Bahria Town, G-11")
            cats=st.multiselect("Repair expertise",CATEGORIES)
            years=st.number_input("Years of experience",0,60,0)
            fee=st.number_input("Visit / inspection fee (PKR)",0,100000,0,step=100)
            bio=st.text_area("Short professional introduction",max_chars=500)
            document=st.file_uploader("Verification document (PDF, PNG or JPG; max 5 MB)",type=["pdf","png","jpg","jpeg"])
            consent=st.checkbox("I confirm that the information is accurate.")
            go=st.form_submit_button("Submit registration for review",use_container_width=True)
        if go:
            if not all([name.strip(),email.strip(),pw,phone.strip(),area.strip()]) or not cats: st.error("Complete all required fields and select expertise.")
            elif "@" not in email or len(pw)<8: st.error("Enter a valid email and password of at least 8 characters.")
            elif pw!=confirm: st.error("Passwords do not match.")
            elif not document or not consent: st.error("Upload verification evidence and confirm your details.")
            elif get_user_by_email(email): st.error("Email already registered.")
            else:
                saved=None
                try:
                    saved,original=save_verification_document(document)
                    create_technician(name.strip(),email.strip(),hash_password(pw),phone.strip(),city,area.strip(),", ".join(cats),int(years),bio.strip(),float(fee),saved,original)
                    st.success("Application submitted. Sign in to view your pending status.")
                except ValueError as exc: st.error(str(exc))
                except Exception:
                    if saved: Path(saved).unlink(missing_ok=True)
                    st.error("Could not complete registration. Try again.")

def render_dashboard(user):
    require_role(user,"technician")
    profile=get_technician_profile(user["id"])
    st.title(f"SmartFix Technician Workspace, {user['full_name'].split()[0]} 🔧")
    if not profile: st.error("Technician profile not found."); return
    status=profile["verification_status"]
    if status=="pending": st.warning("Your account is awaiting admin verification. Customer jobs remain unavailable until approval.")
    elif status=="rejected": st.error(f"Verification not approved. Admin note: {profile.get('admin_note') or 'Please contact support.'}")
    else: st.success("Your technician profile is verified.")
    a,b,c=st.columns(3); a.metric("Verification",status.title()); b.metric("Experience",f"{profile['experience_years']} years"); c.metric("Visit fee",f"PKR {profile['visit_fee']:,.0f}")
    with st.container(border=True):
        st.subheader("Your profile")
        st.write(f"**Expertise:** {profile['categories']}")
        st.write(f"**City:** {profile['city']}")
        st.write(f"**Service area:** {profile['service_area']}")
        st.write(f"**Phone:** {profile['phone']}")
        st.write(f"**Introduction:** {profile['bio'] or 'Not provided'}")
        st.write(f"**Document submitted:** {profile['document_original_name'] or 'No document'}")
    st.info("Service requests, chat, quotations and appointment management will be added in the next milestone.")
