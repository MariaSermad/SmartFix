import streamlit as st
from pathlib import Path
from datetime import datetime, date, time
from auth import authenticate,hash_password,start_session,require_role,save_verification_document
from database import create_technician,get_user_by_email,get_technician_profile,initialize_database,get_connection
from styles import apply_styles

CATEGORIES=["Vehicles","Electronics","Plumbing"]
# Earlier profiles used narrower names; show them under the new three when a technician edits their profile.
LEGACY_CATEGORIES={"Cars":"Vehicles","Motorcycles / Bikes":"Vehicles","Washing machines":"Electronics","Refrigerators":"Electronics","Air conditioners":"Electronics"}

def render_auth():
    st.markdown("""<style>
    .stApp{background:linear-gradient(160deg,#FAF8F2,#F2EEE3)!important;color:#26221F!important}
    .stApp h1,.stApp h2,.stApp h3,.stApp label{color:#26221F!important}
    div[data-testid="stForm"]{background:#fff!important;border:1px solid #E7E1D3!important;border-radius:16px!important;box-shadow:0 6px 20px rgba(38,34,31,.07)!important}
    div[data-testid="stTabs"] [role="tab"][aria-selected="true"]{color:#4D3A00!important;background:#F7E7B0!important;border-color:#E0C45C!important}
    div[data-testid="stButton"] button,div[data-testid="stFormSubmitButton"] button{background:linear-gradient(90deg,#2F2A26,#4A423C)!important;color:#fff!important;-webkit-text-fill-color:#fff!important;border:1px solid transparent!important;border-radius:12px!important;font-weight:700!important;box-shadow:0 6px 16px rgba(38,34,31,.18)!important}
    div[data-testid="stButton"] button *,div[data-testid="stFormSubmitButton"] button *{color:#fff!important;-webkit-text-fill-color:#fff!important;fill:#fff!important}
    div[data-testid="stButton"] button:hover,div[data-testid="stFormSubmitButton"] button:hover{filter:brightness(1.2);color:#fff!important}
    div[data-testid="stTextInput"] input,div[data-testid="stNumberInput"] input,div[data-testid="stTextArea"] textarea,div[data-baseweb="select"]>div{border-color:#BDB5A6!important;background:#fff!important;border-radius:10px!important}
    div[data-testid="stTextInput"] input:focus,div[data-testid="stNumberInput"] input:focus,div[data-testid="stTextArea"] textarea:focus{border-color:#B45309!important;box-shadow:0 0 0 2px rgba(180,83,9,.15)!important}
    span[data-baseweb="tag"]{background:#F7E7B0!important;color:#4D3A00!important}
    span[data-baseweb="tag"] *{color:#4D3A00!important}
    </style>""",unsafe_allow_html=True)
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

def _section_heading(title,description):
    st.markdown(f"<div class='tech-section-title'>{title}</div><div class='tech-section-subtitle'>{description}</div>",unsafe_allow_html=True)

def _empty_state(message,key):
    with st.container(key=f"tech_empty_state_{key}"):
        st.markdown(f"<div class='tech-empty-state'>{message}</div>",unsafe_allow_html=True)

def _flash_action(message):
    st.session_state["technician_action_feedback"]=message
    st.rerun()

def render_dashboard(user):
    require_role(user,"technician")
    feedback=st.session_state.pop("technician_action_feedback",None)
    if feedback: st.toast(feedback,icon="✅")
    profile=get_technician_profile(user["id"])
    st.markdown("""<style>
    .block-container{max-width:1320px;padding-top:3.5rem!important;padding-bottom:3.25rem}
    [data-testid="stSidebar"]{display:none}
    header[data-testid="stHeader"],#MainMenu,footer{display:none!important}
    .block-container{padding-left:clamp(1rem,4vw,3.5rem);padding-right:clamp(1rem,4vw,3.5rem)}
    h1,h2,h3{color:#17384a;letter-spacing:-.025em}
    h2{font-size:1.35rem!important;font-weight:750!important;margin:.3rem 0 .9rem!important}
    p,[data-testid="stMarkdownContainer"]{color:#354c5a}
    .st-key-tech_navbar{position:fixed;top:0;left:50%;transform:translateX(-50%);width:calc(100vw - 2rem);max-width:1175px;box-sizing:border-box;z-index:1000;background:rgba(255,255,255,.98);backdrop-filter:blur(10px);border:1px solid #dbe5ea;border-radius:0 0 16px 16px;padding:.65rem 1.15rem;margin:0;box-shadow:0 5px 18px rgba(20,58,76,.09)}
    .st-key-tech_navbar [data-testid="stHorizontalBlock"]{align-items:center!important;min-height:3.2rem}
    .st-key-tech_navbar [data-testid="column"]{display:flex;flex-direction:column;justify-content:center}
    .st-key-tech_navbar [data-testid="column"]:first-child{position:relative;top:-.8rem}
    .st-key-tech_navbar [data-testid="column"]:last-child{position:relative;top:.3rem}
    .st-key-tech_navbar [data-testid="column"]:first-child [data-testid="stMarkdownContainer"]{height:auto!important;min-height:2.55rem!important;display:block!important;margin:0!important;padding:0!important}
    .tech-user{display:flex;align-items:center;gap:.8rem;height:2.55rem;min-height:2.55rem;margin:0;padding:0}
    .tech-user>div:last-child{display:flex;flex-direction:column;justify-content:center;margin:0;padding:0}
    .tech-avatar{width:2.55rem;height:2.55rem;flex:0 0 2.55rem;border-radius:50%;display:grid;place-items:center;background:linear-gradient(145deg,#167d7c,#135e72);box-shadow:0 3px 9px rgba(19,94,114,.2)}
    .tech-avatar svg{width:1.35rem;height:1.35rem;fill:#fff}
    .tech-account-name{font-size:.96rem;font-weight:750;color:#17384a;letter-spacing:-.02em;line-height:1.25}
    .tech-account-label{font-size:.7rem;color:#71818b;margin-top:.12rem;line-height:1.25}
    .st-key-tech_navbar button{background:#147b78!important;border:1px solid #147b78!important;color:#fff!important;border-radius:10px!important;font-weight:700!important;transition:all .15s ease;box-shadow:0 2px 6px rgba(20,58,76,.08)}
    .st-key-tech_navbar [data-testid="stButton"] button{position:relative;top:.48rem}
    .st-key-tech_navbar button, .st-key-tech_navbar button *{color:#fff!important;fill:#fff!important}
    .st-key-tech_navbar button:hover{background:#0f6668!important;border-color:#0f6668!important;color:#fff!important;box-shadow:0 4px 11px rgba(20,100,104,.16)}
    .tech-status{display:inline-flex;align-items:center;gap:.4rem;border:1px solid #b7dfd1;background:#eff9f4;color:#187357;padding:.43rem .8rem;border-radius:99px;font-size:.78rem;font-weight:700;margin:0 0 .55rem}
    .tech-section-title{font-size:1.5rem;font-weight:750;letter-spacing:-.035em;color:#17384a;margin:.15rem 0 .25rem}
    .tech-section-subtitle{font-size:.9rem;color:#6b7f8a;margin:0 0 1.1rem;line-height:1.5}
    .tech-case-status{display:table;text-align:center;font-size:.68rem;font-weight:750;letter-spacing:.06em;color:#176e62;background:#eaf6f2;border:1px solid #d2eae2;padding:.34rem .58rem;border-radius:99px;margin:.5rem 0 .5rem auto}
    [class*="st-key-tech_empty_state"]{box-sizing:border-box;background:#fff!important;border:1px solid #dfe8ec!important;border-radius:12px;padding:.55rem .9rem!important;margin:.45rem 0;min-height:3.1rem;display:flex;align-items:center;box-shadow:0 3px 11px rgba(20,58,76,.035)}
    [class*="st-key-tech_empty_state"] [data-testid="stMarkdown"]{margin:0!important;padding:0!important;width:100%}
    [class*="st-key-tech_empty_state"] [data-testid="stMarkdownContainer"]{margin:0!important;padding:0!important;min-height:1.8rem;display:flex;align-items:center}
    .tech-empty-state{width:100%;background:#fff!important;color:#526a77;font-size:.92rem;line-height:1.4;min-height:1.8rem;display:flex;align-items:center;justify-content:flex-start;text-align:left;margin:0!important;padding:0!important}
    div[data-testid="stTabs"]{margin-top:.2rem}
    div[data-testid="stTabs"] [role="tablist"]{display:flex;gap:.35rem;border:1px solid #dce6e9;border-radius:15px;background:#fff;padding:.38rem;box-shadow:0 5px 18px rgba(20,58,76,.04);overflow-x:auto;scrollbar-width:thin}
    div[data-testid="stTabs"] [role="tab"]{flex:1 0 auto;justify-content:center;font-size:1.05rem!important;font-weight:650!important;color:#607480!important;padding:.72rem 1rem!important;min-height:3.05rem;border:1px solid transparent!important;border-radius:11px!important;transition:all .16s ease;white-space:nowrap}
    div[data-testid="stTabs"] [role="tab"]:hover{background:#f4f8f8!important;color:#205c62!important}
    div[data-testid="stTabs"] [role="tab"] p{font-size:1.05rem!important;font-weight:inherit!important;line-height:1.25!important;margin:0}
    div[data-testid="stTabs"] [role="tab"] span{font-size:1.05rem!important}
    div[data-testid="stTabs"] [role="tab"][aria-selected="true"]{color:#116c6d!important;background:#e8f4f2!important;border-color:#d4eae5!important;box-shadow:inset 0 0 0 1px rgba(17,108,109,.025)}
    div[data-testid="stTabs"] [role="tab"]:focus-visible{outline:2px solid #218d87!important;outline-offset:2px}
    div[data-testid="stTabs"] [data-testid="stTabScrollButton"],div[data-testid="stTabs"] button[aria-label*="scroll"]{display:none!important}
    div[data-testid="stTabs"] [role="tabpanel"]{padding:1.2rem .1rem 0}
    div[data-testid="stVerticalBlockBorderWrapper"]{border-radius:16px!important;border:1px solid #dce5e9!important;background:#fff!important;box-shadow:0 5px 18px rgba(20,58,76,.045);transition:box-shadow .15s ease,border-color .15s ease}
    div[data-testid="stVerticalBlockBorderWrapper"]:hover{border-color:#bfd4d8!important;box-shadow:0 8px 24px rgba(20,58,76,.075)}
    [class*="st-key-tech_card_"]{background:#fff;border:1px solid #dfe8ec;border-radius:18px;padding:1.15rem 1.3rem;margin:.7rem 0 1rem;box-shadow:0 6px 20px rgba(20,58,76,.045);transition:transform .15s ease,box-shadow .15s ease}
    [class*="st-key-tech_card_"]:hover{transform:translateY(-1px);box-shadow:0 10px 25px rgba(20,58,76,.075)}
    div[data-testid="stMetric"]{box-shadow:0 7px 20px rgba(20,58,76,.055);padding:17px 19px!important;min-height:108px;display:flex;flex-direction:column;justify-content:center;border-radius:15px;border:1px solid #dce8e8;border-top:3px solid #168b85;background:linear-gradient(145deg,#fff 0%,#f7fbfa 100%);transition:transform .15s ease,box-shadow .15s ease}
    div[data-testid="stMetric"]:hover{transform:translateY(-2px);box-shadow:0 10px 24px rgba(20,58,76,.09)}
    div[data-testid="stMetricLabel"]{font-size:.78rem!important;font-weight:650!important;letter-spacing:.015em;color:#617681!important;line-height:1.3!important}
    div[data-testid="stMetricValue"]{font-size:1.7rem!important;font-weight:740!important;letter-spacing:-.04em;color:#17384a!important;line-height:1.25!important;white-space:nowrap}
    div[data-testid="stMetricValue"] > div{font-size:inherit!important;font-weight:inherit!important}
    div[data-testid="stMetricDelta"]{font-size:.75rem!important}
    @media(max-width:700px){div[data-testid="stMetric"]{padding:11px 12px!important;min-height:84px}div[data-testid="stMetricValue"]{font-size:1.2rem!important}}
    div[data-testid="stForm"]{background:#fff;border:1px solid #dfe8ec;padding:1.35rem 1.5rem;border-radius:18px;box-shadow:0 6px 20px rgba(20,58,76,.04)}
    div[data-testid="stForm"] div[data-testid="stFormSubmitButton"] button{background:#147b78!important;color:#fff!important;-webkit-text-fill-color:#fff!important;border:1px solid #147b78!important;box-shadow:none!important}
    div[data-testid="stForm"] div[data-testid="stFormSubmitButton"] button *,div[data-testid="stForm"] div[data-testid="stFormSubmitButton"] button p,div[data-testid="stForm"] div[data-testid="stFormSubmitButton"] button span{color:#fff!important;-webkit-text-fill-color:#fff!important;fill:#fff!important}
    div[data-testid="stForm"] div[data-testid="stFormSubmitButton"] button:hover{background:#0f6668!important;color:#fff!important;-webkit-text-fill-color:#fff!important;border-color:#0f6668!important}
    div[data-testid="stForm"] label{font-weight:650;color:#344e5c}
    div[data-testid="stTextInput"] input,div[data-testid="stNumberInput"] input,div[data-testid="stTextArea"] textarea{border-radius:10px!important;border-color:#d5e0e5!important;background:#fbfcfd!important}
    div[data-testid="stTextInput"] input:focus,div[data-testid="stNumberInput"] input:focus,div[data-testid="stTextArea"] textarea:focus{border-color:#168a86!important;box-shadow:0 0 0 2px rgba(22,138,134,.12)!important}
    div.stButton>button,div.stFormSubmitButton>button{border-radius:10px!important;font-weight:700!important;min-height:2.55rem;transition:transform .12s ease,box-shadow .12s ease}
    div[data-testid="stButton"] button,div[data-testid="stFormSubmitButton"] button{background:#147b78!important;color:#fff!important;-webkit-text-fill-color:#fff!important;border:1px solid #147b78!important}
    div[data-testid="stButton"] button *,div[data-testid="stFormSubmitButton"] button *{color:#fff!important;-webkit-text-fill-color:#fff!important;fill:#fff!important}
    div[data-testid="stButton"] button:hover,div[data-testid="stFormSubmitButton"] button:hover{background:#0f6668!important;border-color:#0f6668!important;color:#fff!important;-webkit-text-fill-color:#fff!important}
    div.stButton>button:hover,div.stFormSubmitButton>button:hover{transform:translateY(-1px);box-shadow:0 5px 14px rgba(15,91,93,.16)}
    div[data-testid="stAlert"]{border-radius:13px;background:#fff!important;border:1px solid #dfe8ec!important;box-shadow:0 4px 14px rgba(20,58,76,.035)}
    div[data-testid="stAlert"] p{color:#526a77!important}
    @media(max-width:760px){.block-container{padding-top:3rem!important}.st-key-tech_navbar{width:calc(100vw - 1rem);padding:.5rem .75rem}.st-key-tech_navbar [data-testid="column"]:first-child{top:-.6rem}div[data-testid="stTabs"] [role="tablist"]{justify-content:flex-start}div[data-testid="stTabs"] [role="tab"]{padding:.62rem .72rem!important;font-size:.95rem!important;min-height:2.8rem}div[data-testid="stTabs"] [role="tab"] p,div[data-testid="stTabs"] [role="tab"] span{font-size:.95rem!important}}
    </style>""",unsafe_allow_html=True)
    st.markdown("""<style>
    .stApp:has(.st-key-tech_navbar){background:linear-gradient(160deg,#FAF8F2,#F2EEE3)!important;background-attachment:fixed!important;color:#26221F!important}
    .stApp:has(.st-key-tech_navbar) h1,.stApp:has(.st-key-tech_navbar) h2,.stApp:has(.st-key-tech_navbar) h3,.stApp:has(.st-key-tech_navbar) [data-testid="stMarkdownContainer"]{color:#26221F!important}
    .stApp:has(.st-key-tech_navbar) [data-testid="stCaptionContainer"],.stApp:has(.st-key-tech_navbar) .tech-account-label,.stApp:has(.st-key-tech_navbar) .tech-section-subtitle{color:#655D52!important}
    .stApp:has(.st-key-tech_navbar) .st-key-tech_navbar{background:rgba(255,255,255,.96)!important;border-color:#E7E1D3!important;box-shadow:0 5px 18px rgba(38,34,31,.09)!important}
    .stApp:has(.st-key-tech_navbar) .tech-avatar{background:linear-gradient(145deg,#2F2A26,#4A423C)!important;box-shadow:0 3px 9px rgba(38,34,31,.2)!important}
    .stApp:has(.st-key-tech_navbar) .tech-account-name{color:#26221F!important}
    .stApp:has(.st-key-tech_navbar) .st-key-tech_navbar button{background:linear-gradient(90deg,#2F2A26,#4A423C)!important;border-color:#2F2A26!important;color:#fff!important;-webkit-text-fill-color:#fff!important;box-shadow:0 4px 12px rgba(38,34,31,.18)!important}
    .stApp:has(.st-key-tech_navbar) .st-key-tech_navbar button *{color:#fff!important;-webkit-text-fill-color:#fff!important;fill:#fff!important}
    .stApp:has(.st-key-tech_navbar) .st-key-tech_navbar button:hover{background:#3A342F!important;border-color:#3A342F!important}
    .stApp:has(.st-key-tech_navbar) .tech-status{background:#DCFCE7!important;color:#14532D!important;border-color:#86EFAC!important}
    .stApp:has(.st-key-tech_navbar) .tech-case-status{background:#FEF3C7!important;color:#78350F!important;border-color:#F2C94C!important}
    .stApp:has(.st-key-tech_navbar) .tech-section-title{color:#26221F!important}
    .stApp:has(.st-key-tech_navbar) .tech-section-subtitle{color:#655D52!important}
    .stApp:has(.st-key-tech_navbar) div[data-testid="stTabs"] [role="tablist"]{background:#fff!important;border-color:#E7E1D3!important;box-shadow:0 6px 20px rgba(38,34,31,.07)!important}
    .stApp:has(.st-key-tech_navbar) div[data-testid="stTabs"] [role="tab"]{color:#655D52!important}
    .stApp:has(.st-key-tech_navbar) div[data-testid="stTabs"] [role="tab"]:hover{background:#F1ECDD!important;color:#26221F!important}
    .stApp:has(.st-key-tech_navbar) div[data-testid="stTabs"] [role="tab"][aria-selected="true"]{background:#F7E7B0!important;color:#4D3A00!important;border-color:#E0C45C!important}
    .stApp:has(.st-key-tech_navbar) [class*="st-key-tech_card_"],.stApp:has(.st-key-tech_navbar) [class*="st-key-tech_empty_state"]{background:#fff!important;border-color:#E7E1D3!important;box-shadow:0 6px 20px rgba(38,34,31,.07)!important}
    .stApp:has(.st-key-tech_navbar) .tech-empty-state{background:#fff!important;color:#655D52!important}
    .stApp:has(.st-key-tech_navbar) div[data-testid="stMetric"]{background:linear-gradient(145deg,#fff,#FBF9F3)!important;border-color:#E7E1D3!important;border-top-color:#B45309!important;box-shadow:0 6px 20px rgba(38,34,31,.07)!important}
    .stApp:has(.st-key-tech_navbar) div[data-testid="stMetricLabel"]{color:#655D52!important}
    .stApp:has(.st-key-tech_navbar) div[data-testid="stMetricValue"]{color:#26221F!important}
    .stApp:has(.st-key-tech_navbar) div[data-testid="stForm"]{background:#fff!important;border-color:#E7E1D3!important;box-shadow:0 6px 20px rgba(38,34,31,.07)!important}
    .stApp:has(.st-key-tech_navbar) div[data-testid="stForm"] label{color:#655D52!important}
    .stApp:has(.st-key-tech_navbar) div[data-testid="stTextInput"] input,.stApp:has(.st-key-tech_navbar) div[data-testid="stNumberInput"] input,.stApp:has(.st-key-tech_navbar) div[data-testid="stTextArea"] textarea,.stApp:has(.st-key-tech_navbar) div[data-baseweb="select"]>div{background:#fff!important;border-color:#BDB5A6!important}
    .stApp:has(.st-key-tech_navbar) div[data-testid="stTextInput"] input:focus,.stApp:has(.st-key-tech_navbar) div[data-testid="stNumberInput"] input:focus,.stApp:has(.st-key-tech_navbar) div[data-testid="stTextArea"] textarea:focus{border-color:#B45309!important;box-shadow:0 0 0 2px rgba(180,83,9,.15)!important}
    .stApp:has(.st-key-tech_navbar) div[data-testid="stButton"] button,.stApp:has(.st-key-tech_navbar) div[data-testid="stFormSubmitButton"] button{background:linear-gradient(90deg,#2F2A26,#4A423C)!important;border-color:#2F2A26!important;color:#fff!important;-webkit-text-fill-color:#fff!important;box-shadow:0 6px 16px rgba(38,34,31,.18)!important}
    .stApp:has(.st-key-tech_navbar) div[data-testid="stButton"] button *, .stApp:has(.st-key-tech_navbar) div[data-testid="stFormSubmitButton"] button *{color:#fff!important;-webkit-text-fill-color:#fff!important;fill:#fff!important}
    .stApp:has(.st-key-tech_navbar) div[data-testid="stButton"] button:hover,.stApp:has(.st-key-tech_navbar) div[data-testid="stFormSubmitButton"] button:hover{filter:brightness(1.2)!important}
    .stApp:has(.st-key-tech_navbar) div[data-testid="stAlert"]{background:#fff!important;border-color:#E7E1D3!important}
    .stApp:has(.st-key-tech_navbar) div[data-testid="stAlert"] p{color:#26221F!important}
    </style>""",unsafe_allow_html=True)
    with st.container(key="tech_navbar"):
        head_left,head_right=st.columns([5,1],vertical_alignment="center")
        head_left.markdown(f"<div class='tech-user'><div class='tech-avatar'><svg viewBox='0 0 24 24' aria-hidden='true'><path d='M12 12c2.35 0 4.25-1.9 4.25-4.25S14.35 3.5 12 3.5 7.75 5.4 7.75 7.75 9.65 12 12 12Zm0 2c-3.23 0-8 1.62-8 4.85V21h16v-2.15C20 15.62 15.23 14 12 14Z'/></svg></div><div><div class='tech-account-name'>{user['full_name']}</div><div class='tech-account-label'>Technician account</div></div></div>",unsafe_allow_html=True)
        if head_right.button("Sign out",use_container_width=True):
            from auth import logout
            logout()
            st.rerun()
    if not profile:
        st.error("Technician profile not found."); return
    status=profile["verification_status"]
    status_label={"verified":"Verified technician · Workspace active","pending":"Application pending review","rejected":"Verification needs attention"}.get(status,"Verification status")
    st.markdown(f"<div class='tech-status'>● &nbsp;{status_label}</div>",unsafe_allow_html=True)
    if status=="rejected": st.caption(f"Admin note: {profile.get('admin_note') or 'Please contact support.'}")
    with get_connection() as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS technician_case_assignments (repair_request_id INTEGER PRIMARY KEY, technician_id INTEGER NOT NULL, assigned_at TEXT NOT NULL, FOREIGN KEY(repair_request_id) REFERENCES repair_requests(id) ON DELETE CASCADE, FOREIGN KEY(technician_id) REFERENCES users(id) ON DELETE CASCADE)")
        requests=conn.execute("SELECT r.*,u.full_name AS customer_name,u.email AS customer_email,x.technician_id FROM repair_requests r JOIN users u ON u.id=r.customer_id LEFT JOIN technician_case_assignments x ON x.repair_request_id=r.id ORDER BY r.id DESC").fetchall()
        requests=[dict(row) for row in requests]
        appointments=[dict(row) for row in conn.execute("SELECT a.*,r.category,r.issue_description,u.full_name AS customer_name FROM appointments a JOIN repair_requests r ON r.id=a.repair_request_id JOIN users u ON u.id=r.customer_id WHERE a.technician_id=? ORDER BY a.scheduled_at",(user['id'],)).fetchall()]
        quotes=[dict(row) for row in conn.execute("SELECT q.*,r.category,r.issue_description FROM quotations q JOIN repair_requests r ON r.id=q.repair_request_id WHERE q.technician_id=? ORDER BY q.id DESC",(user['id'],)).fetchall()]
    assigned=[r for r in requests if r.get('technician_id')==user['id'] and r['status'] in ('accepted','in_progress','quoted','completed')]
    demo_mode=not requests and not appointments and not quotes
    if demo_mode:
        demo_key=f"technician_demo_state_{user['id']}"
        if demo_key not in st.session_state or st.session_state[demo_key].get("version") != 2:
            st.session_state[demo_key]={
                "version":2,
                "requests":[
                    {"id":"DEMO-104","customer_name":"Sara Khan","customer_email":"sara@example.test","category":"Air conditioners","issue_description":"AC is running but the room is not cooling. The filter was cleaned last week; issue started two days ago.","status":"open","created_at":"Today · 9:20 AM","technician_id":None,"demo":True},
                    {"id":"DEMO-103","customer_name":"Usman Ali","customer_email":"usman@example.test","category":"Washing machines","issue_description":"Machine fills with water but does not drain at the end of the cycle.","status":"open","created_at":"Today · 8:05 AM","technician_id":None,"demo":True},
                    {"id":"DEMO-102","customer_name":"Ayesha Malik","customer_email":"ayesha@example.test","category":"Refrigerators","issue_description":"Fridge is making an intermittent buzzing sound and cooling seems weaker than usual.","status":"open","created_at":"Yesterday · 4:30 PM","technician_id":None,"demo":True},
                ],
                "quotes":[],
                "appointments":[],
            }
        demo_state=st.session_state[demo_key]
        requests=demo_state['requests']
        assigned=[r for r in requests if r.get('technician_id')==user['id'] and r['status'] in ('accepted','in_progress','quoted','completed')]
        quotes=demo_state['quotes']
        appointments=demo_state['appointments']
    inbox,work,estimates,calendar,account=st.tabs([
        ":material/inbox: New Requests",
        ":material/handyman: Active Jobs",
        ":material/request_quote: Estimates",
        ":material/calendar_month: Schedule",
        ":material/account_circle: Profile",
    ])
    with inbox:
        metrics=st.columns(3)
        metrics[0].metric("Open requests",sum(r['status']=='open' and r.get('technician_id') is None for r in requests) if status=='verified' else '—')
        metrics[1].metric("My estimates",len(quotes))
        metrics[2].metric("Appointments",len(appointments))
        _section_heading("Customer requests","Review new repair cases and decide which work you can take on.")
        if status!='verified': _empty_state("Requests become available after admin verification.","requests")
        elif not requests: st.info("No customer requests yet. New cases will appear here.")
        else:
            for req in requests:
                if req['status']!='open' or req.get('technician_id') is not None: continue
                with st.container(key=f"tech_card_request_{req['id']}"):
                    title_col,status_col=st.columns([5,1])
                    title_col.markdown(f"#### {req['category']}")
                    title_col.caption(f"Case #{req['id']} · Submitted {req['created_at']}")
                    status_col.markdown("<div class='tech-case-status'>OPEN</div>",unsafe_allow_html=True)
                    st.markdown("**Customer’s description**")
                    st.write(req['issue_description'])
                    st.caption(f"REQUESTED BY  ·  {req['customer_name']}")
                    with st.expander("View customer contact"):
                        st.write(f"Email: {req['customer_email']}")
                    if req.get('demo'):
                        if st.button("Accept request",key=f"demo_req_{req['id']}",type="primary"):
                            req['technician_id']=user['id']; req['status']='accepted'
                            _flash_action("Request accepted and added to Active Jobs.")
                    elif st.button("Accept request",key=f"accept_{req['id']}",type="primary"):
                        with get_connection() as conn:
                            conn.execute("INSERT INTO technician_case_assignments(repair_request_id,technician_id,assigned_at) VALUES(?,?,?)",(req['id'],user['id'],datetime.now().astimezone().isoformat()))
                            conn.execute("UPDATE repair_requests SET status='accepted' WHERE id=? AND status='open'",(req['id'],))
                        _flash_action("Request accepted and added to Active Jobs.")
    with work:
        _section_heading("Active cases","Track accepted work and keep the customer’s case progress up to date.")
        if not assigned: _empty_state("Accepted cases will be listed here.","jobs")
        for req in assigned:
            with st.container(key=f"tech_card_job_{req['id']}"):
                title_col,status_col=st.columns([5,1])
                title_col.markdown(f"#### {req['category']}")
                title_col.caption(f"Case #{req['id']} · {req['created_at']}")
                status_col.markdown(f"<div class='tech-case-status'>{req['status'].replace('_',' ').upper()}</div>",unsafe_allow_html=True)
                st.caption(f"CUSTOMER  ·  {req['customer_name']}")
                st.markdown("**Customer’s description**")
                st.write(req['issue_description'])
                existing_quote=next((q for q in quotes if str(q['repair_request_id'])==str(req['id'])),None)
                if req.get('demo'):
                    next_status=st.selectbox("Case status",["accepted","in_progress","completed"],index={"accepted":0,"in_progress":1,"completed":2}.get(req['status'],0),key=f"status_{req['id']}")
                    if st.button("Save status",key=f"save_status_{req['id']}"):
                        req['status']=next_status
                        _flash_action(f"Case marked {next_status.replace('_',' ')}.")
                    with st.expander("Prepare estimate"):
                        with st.form(f"demo_quote_{req['id']}"):
                            labor=st.number_input("Labor (PKR)",min_value=0.0,step=500.0,value=float(existing_quote['labor_cost']) if existing_quote else 0.0,key=f"demo_labor_{req['id']}")
                            parts=st.number_input("Parts (PKR)",min_value=0.0,step=500.0,value=float(existing_quote['parts_cost']) if existing_quote else 0.0,key=f"demo_parts_{req['id']}")
                            other=st.number_input("Other (PKR)",min_value=0.0,step=500.0,value=float(existing_quote['other_cost']) if existing_quote else 0.0,key=f"demo_other_{req['id']}")
                            note=st.text_area("Scope, assumptions and estimate validity",value=existing_quote.get('notes','') if existing_quote else '',key=f"demo_note_{req['id']}")
                            submit=st.form_submit_button("Update estimate" if existing_quote else "Send estimate")
                        if submit:
                            if existing_quote:
                                existing_quote.update({"labor_cost":labor,"parts_cost":parts,"other_cost":other,"notes":note.strip()})
                            else:
                                demo_state['quotes'].insert(0,{"id":f"DEMO-Q{len(demo_state['quotes'])+1}","repair_request_id":req['id'],"category":req['category'],"issue_description":req['issue_description'],"labor_cost":labor,"parts_cost":parts,"other_cost":other,"notes":note.strip()})
                            req['status']='quoted'
                            _flash_action("Estimate updated." if existing_quote else "Estimate added.")
                    with st.expander("Propose appointment"):
                        existing_appt=next((a for a in appointments if str(a['repair_request_id'])==str(req['id'])),None)
                        default_when=None
                        if existing_appt and existing_appt.get('scheduled_iso'):
                            try: default_when=datetime.fromisoformat(existing_appt['scheduled_iso'])
                            except ValueError: pass
                        with st.form(f"demo_appt_{req['id']}"):
                            day=st.date_input("Date",value=default_when.date() if default_when else date.today(),min_value=date.today(),key=f"demo_day_{req['id']}")
                            slot=st.time_input("Time",value=default_when.time() if default_when else time(10,0),key=f"demo_time_{req['id']}")
                            book=st.form_submit_button("Update appointment" if existing_appt else "Propose time")
                        if book:
                            proposed=datetime.combine(day,slot).astimezone()
                            if existing_appt:
                                existing_appt.update({"scheduled_iso":proposed.isoformat(),"scheduled_at":proposed.strftime("%a, %d %b · %I:%M %p")})
                            else:
                                demo_state['appointments'].insert(0,{"id":f"DEMO-A{len(demo_state['appointments'])+1}","scheduled_iso":proposed.isoformat(),"scheduled_at":proposed.strftime("%a, %d %b · %I:%M %p"),"status":"requested","category":req['category'],"issue_description":req['issue_description'],"customer_name":req['customer_name'],"repair_request_id":req['id']})
                            _flash_action("Appointment updated." if existing_appt else "Appointment proposed.")
                    continue
                next_status=st.selectbox("Case status",["accepted","in_progress","completed"],index={"accepted":0,"in_progress":1,"completed":2}.get(req['status'],0),key=f"status_{req['id']}")
                if st.button("Save status",key=f"save_status_{req['id']}"):
                    with get_connection() as conn: conn.execute("UPDATE repair_requests SET status=? WHERE id=?",(next_status,req['id']))
                    _flash_action(f"Case marked {next_status.replace('_',' ')}.")
                with st.expander("Prepare estimate"):
                    with st.form(f"quote_{req['id']}"):
                        labor=st.number_input("Labor (PKR)",min_value=0.0,step=500.0,value=float(existing_quote['labor_cost']) if existing_quote else 0.0,key=f"labor_{req['id']}")
                        parts=st.number_input("Parts (PKR)",min_value=0.0,step=500.0,value=float(existing_quote['parts_cost']) if existing_quote else 0.0,key=f"parts_{req['id']}")
                        other=st.number_input("Other (PKR)",min_value=0.0,step=500.0,value=float(existing_quote['other_cost']) if existing_quote else 0.0,key=f"other_{req['id']}")
                        note=st.text_area("Scope, assumptions and estimate validity",value=existing_quote.get('notes','') if existing_quote else '',key=f"note_{req['id']}")
                        submit=st.form_submit_button("Update estimate" if existing_quote else "Send estimate")
                    if submit:
                        with get_connection() as conn:
                            if existing_quote:
                                conn.execute("UPDATE quotations SET labor_cost=?,parts_cost=?,other_cost=?,notes=?,status='submitted' WHERE id=? AND technician_id=?",(labor,parts,other,note.strip(),existing_quote['id'],user['id']))
                            else:
                                conn.execute("INSERT INTO quotations(repair_request_id,technician_id,labor_cost,parts_cost,other_cost,notes,status,created_at) VALUES(?,?,?,?,?,?,?,?)",(req['id'],user['id'],labor,parts,other,note.strip(),'submitted',datetime.now().astimezone().isoformat()))
                            conn.execute("UPDATE repair_requests SET status='quoted' WHERE id=?",(req['id'],))
                        _flash_action("Estimate updated." if existing_quote else "Estimate sent and saved.")
                with st.expander("Propose appointment"):
                    existing_appt=next((a for a in appointments if a['repair_request_id']==req['id']),None)
                    existing_when=None
                    if existing_appt:
                        try: existing_when=datetime.fromisoformat(existing_appt['scheduled_at'])
                        except ValueError: pass
                    with st.form(f"appt_{req['id']}"):
                        day=st.date_input("Date",value=existing_when.date() if existing_when else date.today(),min_value=date.today(),key=f"day_{req['id']}")
                        slot=st.time_input("Time",value=existing_when.time() if existing_when else time(10,0),key=f"time_{req['id']}")
                        book=st.form_submit_button("Update appointment" if existing_appt else "Propose time")
                    if book:
                        scheduled=datetime.combine(day,slot).astimezone().isoformat()
                        with get_connection() as conn:
                            if existing_appt:
                                conn.execute("UPDATE appointments SET scheduled_at=?,status='requested' WHERE id=? AND technician_id=?",(scheduled,existing_appt['id'],user['id']))
                            else:
                                conn.execute("INSERT INTO appointments(repair_request_id,technician_id,scheduled_at,status,created_at) VALUES(?,?,?,?,?)",(req['id'],user['id'],scheduled,'requested',datetime.now().astimezone().isoformat()))
                        _flash_action("Appointment updated." if existing_appt else "Appointment proposal saved.")
    with estimates:
        _section_heading("Estimates sent","Keep your pricing transparent with a clear breakdown of labor, parts, and other costs.")
        if not quotes: _empty_state("Estimates you send for accepted cases will appear here.","estimates")
        for q in quotes:
            with st.container(key=f"tech_card_estimate_{q['id']}"):
                quote_title,quote_status=st.columns([5,1])
                quote_title.markdown(f"#### {q['category']}")
                quote_title.caption(f"CASE #{q['repair_request_id']} · ESTIMATE SUMMARY")
                quote_status.markdown("<div class='tech-case-status'>SENT</div>",unsafe_allow_html=True)
                st.write(q['issue_description'])
                cost_cols=st.columns(4)
                cost_cols[0].metric("Labor",f"PKR {q['labor_cost']:,.0f}")
                cost_cols[1].metric("Parts",f"PKR {q['parts_cost']:,.0f}")
                cost_cols[2].metric("Other",f"PKR {q['other_cost']:,.0f}")
                cost_cols[3].metric("Estimate total",f"PKR {q['labor_cost']+q['parts_cost']+q['other_cost']:,.0f}")
                if q['notes']:
                    st.markdown("**Scope and notes**")
                    st.write(q['notes'])
    with calendar:
        _section_heading("Appointments","Review proposed customer visits and their current status.")
        if not appointments: _empty_state("Proposed visits will appear here.","appointments")
        for appt in appointments:
            with st.container(key=f"tech_card_appointment_{appt['id']}"):
                appt_title,appt_status=st.columns([4,1])
                appt_title.markdown(f"#### {appt['category']}")
                appt_title.caption(f"Case #{appt['repair_request_id']} · {appt['scheduled_at']}")
                appt_status.markdown(f"<div class='tech-case-status'>{appt['status'].replace('_',' ').upper()}</div>",unsafe_allow_html=True)
                st.caption(f"CUSTOMER  ·  {appt['customer_name']}")
                st.markdown("**Case details**")
                st.write(appt['issue_description'])
    with account:
        st.markdown("<div class='tech-section-title'>Profile settings</div><div class='tech-section-subtitle'>Manage the professional details customers use to understand your services and contact you.</div>",unsafe_allow_html=True)
        with st.form("technician_profile_settings"):
            col1,col2=st.columns(2)
            with col1:
                full_name=st.text_input("Full name",value=user['full_name'])
                email=st.text_input("Email address",value=user['email'])
                phone=st.text_input("Phone number",value=profile['phone'])
                city=st.selectbox("City",["Rawalpindi","Islamabad","Other"],index=["Rawalpindi","Islamabad","Other"].index(profile['city']) if profile['city'] in ["Rawalpindi","Islamabad","Other"] else 2)
                area=st.text_input("Areas you serve",value=profile['service_area'])
            with col2:
                current_categories=[x.strip() for x in (profile.get('categories') or '').split(',') if x.strip()]
                cats=st.multiselect("Repair expertise",CATEGORIES,default=list(dict.fromkeys(LEGACY_CATEGORIES.get(x,x) for x in current_categories if LEGACY_CATEGORIES.get(x,x) in CATEGORIES)))
                years=st.number_input("Years of experience",min_value=0,max_value=60,value=int(profile['experience_years']))
                fee=st.number_input("Visit / inspection fee (PKR)",min_value=0.0,max_value=100000.0,value=float(profile['visit_fee'] or 0),step=100.0)
                bio=st.text_area("Professional introduction",value=profile.get('bio') or '',max_chars=500,height=125)
            st.caption(f"Verification: {status.title()} · Verification document: {profile.get('document_original_name') or 'None'}")
            save=st.form_submit_button("Save profile changes",type="primary",use_container_width=True)
        if save:
            clean_email=email.strip().lower()
            existing=get_user_by_email(clean_email)
            valid_email="@" in clean_email and "." in clean_email.rsplit("@",1)[-1]
            if not full_name.strip() or not phone.strip() or not area.strip() or not cats:
                st.error("Enter your name, phone, service area and at least one area of expertise.")
            elif not valid_email:
                st.error("Enter a valid email address.")
            elif existing and existing['id']!=user['id']:
                st.error("That email address is already in use.")
            else:
                with get_connection() as conn:
                    conn.execute("UPDATE users SET full_name=?,email=? WHERE id=?",(full_name.strip(),clean_email,user['id']))
                    conn.execute("UPDATE technician_profiles SET phone=?,city=?,service_area=?,categories=?,experience_years=?,bio=?,visit_fee=? WHERE user_id=?",(phone.strip(),city,area.strip(),", ".join(cats),int(years),bio.strip(),float(fee),user['id']))
                st.session_state['user']['full_name']=full_name.strip()
                st.session_state['user']['email']=clean_email
                _flash_action("Profile changes saved.")
        if profile.get('admin_note'):
            st.info(f"Admin review note: {profile['admin_note']}")


if __name__ == "__main__":
    st.set_page_config(page_title="SmartFix | Technician Portal", page_icon="🔧", layout="wide")
    initialize_database()
    apply_styles()
    current_user=st.session_state.get("user")
    if current_user and current_user.get("role")=="technician":
        render_dashboard(current_user)
    else:
        render_auth()