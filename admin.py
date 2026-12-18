from pathlib import Path
import streamlit as st
from auth import authenticate,start_session,require_role
from database import count_users,count_technicians,list_technicians,set_technician_status

def render_auth():
    st.subheader("Administrator access")
    st.caption("Admin accounts are created from private settings. Public admin registration is disabled.")
    with st.form("admin_login"):
        email=st.text_input("Admin email")
        pw=st.text_input("Admin password",type="password")
        go=st.form_submit_button("Secure admin sign in",use_container_width=True)
    if go:
        user=authenticate(email,pw,"admin")
        if user: start_session(user); st.rerun()
        else: st.error("Invalid admin credentials. Check private admin settings.")

def render_dashboard(user):
    require_role(user,"admin")
    st.title("SmartFix Admin Control Centre 🛡️")
    st.caption("Review technician applications and oversee SmartFix.")
    a,b,c,d=st.columns(4)
    a.metric("Total accounts",count_users())
    b.metric("Customers",count_users("customer"))
    c.metric("Technicians",count_technicians())
    d.metric("Pending reviews",count_technicians("pending"))
    pending=list_technicians("pending")
    verified=list_technicians("verified")
    rejected=list_technicians("rejected")
    tab1,tab2,tab3=st.tabs([f"Pending ({len(pending)})",f"Verified ({len(verified)})",f"Rejected ({len(rejected)})"])
    with tab1:
        if not pending: st.success("No pending applications.")
        for tech in pending:
            with st.container(border=True):
                st.subheader(tech["full_name"])
                st.write(f"**Email:** {tech['email']} | **Phone:** {tech['phone']}")
                st.write(f"**Location:** {tech['city']} — {tech['service_area']}")
                st.write(f"**Expertise:** {tech['categories']}")
                st.write(f"**Experience:** {tech['experience_years']} years | **Visit fee:** PKR {tech['visit_fee']:,.0f}")
                st.write(f"**Document:** {tech['document_original_name']}")
                path=tech.get("document_path")
                if path and Path(path).is_file():
                    st.download_button("Download verification document",Path(path).read_bytes(),file_name=tech["document_original_name"] or "verification",key=f"doc_{tech['id']}")
                note=st.text_input("Admin review note",key=f"note_{tech['id']}")
                left,right=st.columns(2)
                if left.button("Approve",key=f"approve_{tech['id']}",use_container_width=True):
                    set_technician_status(user["id"],tech["id"],"verified",note)
                    st.rerun()
                if right.button("Reject",key=f"reject_{tech['id']}",use_container_width=True):
                    set_technician_status(user["id"],tech["id"],"rejected",note)
                    st.rerun()
    with tab2:
        if not verified: st.info("No verified technicians yet.")
        for tech in verified:
            with st.container(border=True):
                st.write(f"**{tech['full_name']}** — {tech['categories']}")
                if st.button("Return to pending",key=f"pending_{tech['id']}"):
                    set_technician_status(user["id"],tech["id"],"pending","Returned for review")
                    st.rerun()
    with tab3:
        if not rejected: st.info("No rejected applications.")
        for tech in rejected:
            st.write(f"**{tech['full_name']}** — {tech.get('admin_note') or 'No review note'}")
