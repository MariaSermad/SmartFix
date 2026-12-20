import html,re
from datetime import datetime,timezone
from pathlib import Path
import streamlit as st
from auth import authenticate,start_session,require_role,hash_password
from database import count_users,count_technicians,list_technicians,set_technician_status,get_connection,get_user_by_email
from styles import apply_admin_styles

NAV_ITEMS=["Verification Queue","All Users","Add Admin"]
CHECKS=["Profile is real and verifiable: name, email and phone match, and the person is actually registered.",
        "Certificate or licence is authentic.",
        "Category, expertise and service area match the certificate."]
BADGES={"verified":("b-green","Verified by admin"),"pending":("b-amber","Pending review"),"rejected":("b-red","Rejected")}
IMAGE_TYPES={".png",".jpg",".jpeg"}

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

# ---------- small helpers (HTML is escaped before it is shown) ----------
def _e(value):
    return html.escape("—" if value in (None,"") else str(value))

def _badge(status):
    cls,label=BADGES.get(status,("b-gray",str(status).title()))
    return f"<span class='badge {cls}'>{label}</span>"

def _head(title,description):
    st.markdown(f"<div class='sf-head'><div><h1>{title}</h1><p class='muted'>{description}</p></div></div>",unsafe_allow_html=True)

def _details(rows):
    return "<dl class='details'>"+"".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k,v in rows)+"</dl>"

def _table(headers,rows):
    head="".join(f"<th>{h}</th>" for h in headers)
    body="".join("<tr>"+"".join(f"<td>{c}</td>" for c in row)+"</tr>" for row in rows)
    return f"<div class='table-wrap'><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>"

def _flash(message):
    st.session_state["admin_action_feedback"]=message
    st.rerun()

def _list_users():
    with get_connection() as c:
        rows=c.execute("SELECT u.id,u.full_name,u.email,u.role,p.phone,p.verification_status FROM users u LEFT JOIN technician_profiles p ON p.user_id=u.id ORDER BY u.id").fetchall()
    return [dict(r) for r in rows]

def _sidebar_nav():
    with st.sidebar:
        with st.container(key="admin_nav"):
            return st.radio("Admin navigation",NAV_ITEMS,key="admin_navigation",label_visibility="collapsed")

# ---------- admin: verification queue ----------
def _review_card(user,tech):
    tid=tech["id"]
    with st.container(border=True,key=f"admin_card_{tid}"):
        st.markdown(f"<div class='card-top'><strong>{_e(tech['full_name'])}</strong>{_badge('pending')}</div>"+_details([
            ("Email",_e(tech["email"])),("Phone",_e(tech["phone"])),("Expertise",_e(tech["categories"])),
            ("Experience",f"{_e(tech['experience_years'])} years"),("Service area",f"{_e(tech['city'])} — {_e(tech['service_area'])}"),
            ("Visit fee",f"PKR {tech['visit_fee'] or 0:,.0f}"),("Certificate file",_e(tech["document_original_name"])),
        ]),unsafe_allow_html=True)
        if tech.get("bio"): st.markdown(f"<p class='muted'>{_e(tech['bio'])}</p>",unsafe_allow_html=True)
        path=tech.get("document_path")
        data=None
        if path and Path(path).is_file():
            try: data=Path(path).read_bytes()
            except OSError: data=None
        if data and Path(path).suffix.lower() in IMAGE_TYPES: st.image(data)
        else: st.markdown("<p class='muted'>No image preview. Open the original file before approving.</p>",unsafe_allow_html=True)
        if data:
            st.download_button("Download verification document",data,file_name=tech["document_original_name"] or "verification",key=f"doc_{tid}")
        with st.container(key=f"admin_checks_{tid}"):
            st.markdown("<div class='checks-legend'>Admin checks (all three are needed to approve)</div>",unsafe_allow_html=True)
            ticked=[st.checkbox(text,key=f"chk{i}_{tid}") for i,text in enumerate(CHECKS)]
        note=st.text_input("Reason (required if you reject)",key=f"note_{tid}")
        left,right=st.columns(2)
        if left.button("Approve and verify",key=f"approve_{tid}",disabled=not all(ticked),use_container_width=True):
            set_technician_status(user["id"],tid,"verified","")
            _flash(f"{tech['full_name']} is now verified and visible to customers.")
        if right.button("Reject",key=f"reject_{tid}",use_container_width=True):
            if not note.strip(): st.toast("Write a reason before rejecting.",icon="⚠️")
            else:
                set_technician_status(user["id"],tid,"rejected",note.strip())
                _flash(f"{tech['full_name']} was rejected.")

def _render_queue(user):
    _head("Verification queue","Technicians appear to customers only after you approve them.")
    a,b,c,d=st.columns(4)
    a.metric("Total accounts",count_users())
    b.metric("Customers",count_users("customer"))
    c.metric("Technicians",count_technicians())
    d.metric("Pending reviews",count_technicians("pending"))
    pending=list_technicians("pending")
    if not pending: st.markdown("<div class='banner ok'>No technicians are waiting for review.</div>",unsafe_allow_html=True)
    else:
        cols=st.columns(2)
        for i,tech in enumerate(pending):
            with cols[i%2]: _review_card(user,tech)
    done=list_technicians("verified")+list_technicians("rejected")
    st.markdown("<h2 class='section-title'>Reviewed technicians</h2>",unsafe_allow_html=True)
    if not done: st.markdown("<p class='muted'>No technicians have been reviewed yet.</p>",unsafe_allow_html=True)
    else:
        rows=[[f"<b>{_e(t['full_name'])}</b>",_e(t["email"]),_e(t["categories"]),
               _badge(t["verification_status"])+(f"<br><span class='muted'>{_e(t['admin_note'])}</span>" if t["verification_status"]=="rejected" else "")] for t in done]
        st.markdown(_table(["Applicant","Email","Expertise","Status"],rows),unsafe_allow_html=True)
        with st.container(key="admin_return"):
            st.markdown("<b>Return a technician to pending review</b>",unsafe_allow_html=True)
            names={t["id"]:f"{t['full_name']} ({t['verification_status']})" for t in done}
            pick=st.selectbox("Technician",list(names),format_func=names.get,key="admin_return_pick")
            if st.button("Return to pending",key="pending_return_btn"):
                set_technician_status(user["id"],pick,"pending","Returned for review")
                _flash(f"{names[pick].split(' (')[0]} was returned to pending review.")

# ---------- admin: all users ----------
def _render_users():
    _head("All users","Everyone registered on SmartFix.")
    rows=[[f"<b>{_e(u['full_name'])}</b>",_e(u["email"]),_e(u["phone"]),_e(u["role"].title()),
           _badge(u["verification_status"]) if u["role"]=="technician" and u["verification_status"] else "<span class='badge b-green'>Active</span>"] for u in _list_users()]
    st.markdown(_table(["Name","Email","Phone","Role","Status"],rows),unsafe_allow_html=True)

# ---------- admin: add another admin (only a signed-in admin can reach this page) ----------
def _password_problems(pw):
    rules=[(len(pw)>=8,"at least 8 characters"),(re.search(r"[a-z]",pw),"a lowercase letter"),(re.search(r"[A-Z]",pw),"an uppercase letter"),
           (re.search(r"[0-9]",pw),"a number"),(re.search(r"[^A-Za-z0-9\s]",pw),"a special symbol")]
    return [text for ok,text in rules if not ok]

def _create_admin(actor_id,name,email,password):
    now=datetime.now(timezone.utc).isoformat()
    with get_connection() as c:
        cur=c.execute("INSERT INTO users(full_name,email,password_hash,role,created_at) VALUES(?,?,?,?,?)",(name,email.lower(),hash_password(password),"admin",now))
        c.execute("INSERT INTO audit_log(actor_user_id,action,target_user_id,details,created_at) VALUES(?,?,?,?,?)",(actor_id,"admin_created",cur.lastrowid,email.lower(),now))

def _render_add_admin(user):
    _head("Add admin","Create another administrator account. Only signed-in admins can see this page.")
    n=st.session_state.get("admin_add_n",0)
    with st.form(f"admin_add_{n}"):
        name=st.text_input("Full name")
        email=st.text_input("Email")
        pw=st.text_input("Password",type="password")
        confirm=st.text_input("Confirm password",type="password")
        st.caption("Password needs: at least 8 characters, a lowercase letter, an uppercase letter, a number and a special symbol (! @ # $ % ...).")
        go=st.form_submit_button("Create admin account",use_container_width=True)
    if not go: return
    email=email.strip()
    problems=_password_problems(pw)
    if not name.strip() or not email or not pw: st.error("Fill in the name, email and password.")
    elif not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+",email): st.error("Enter a valid email address.")
    elif get_user_by_email(email): st.error("This email is already registered.")
    elif problems: st.error("Your password must have: "+", ".join(problems)+".")
    elif pw!=confirm: st.error("Passwords do not match.")
    else:
        _create_admin(user["id"],name.strip(),email,pw)
        st.session_state["admin_add_n"]=n+1
        _flash(f"Admin account created for {name.strip()}.")

def render_dashboard(user):
    require_role(user,"admin")
    apply_admin_styles()
    feedback=st.session_state.pop("admin_action_feedback",None)
    if feedback: st.toast(feedback,icon="✅")
    view=_sidebar_nav()
    if view=="All Users": _render_users()
    elif view=="Add Admin": _render_add_admin(user)
    else: _render_queue(user)