import streamlit as st


def apply_styles():
    st.markdown(
        """<style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
        html, body, [class*="css"] {font-family:'DM Sans',sans-serif;}
        .stApp {background:radial-gradient(circle at 8% 0%,rgba(24,153,143,.13),transparent 28%),linear-gradient(180deg,#f5f9fb,#edf3f7);color:#172b3a;}
        .block-container {padding-top:1.8rem;padding-bottom:3rem;max-width:1240px;}
        .smartfix-hero {padding:2.5rem 2.7rem;border-radius:28px;color:white;background:linear-gradient(118deg,#102e43 0%,#126274 58%,#15988d 100%);box-shadow:0 20px 50px rgba(15,48,70,.17);margin-bottom:1.8rem;position:relative;overflow:hidden;}
        .smartfix-hero:after {content:'🔧';position:absolute;right:5%;top:12%;font-size:8rem;opacity:.10;transform:rotate(-18deg);}
        .hero-kicker,.welcome-eyebrow {font-size:.7rem;letter-spacing:.16em;font-weight:800;color:#9ce8dd;}
        .hero-brand {font-size:2.2rem;font-weight:800;letter-spacing:-.04em;margin:.5rem 0;}
        .hero-brand span {color:#91e4d8;}
        .smartfix-hero h1 {font-size:1.65rem;line-height:1.2;color:white;margin:.3rem 0 .6rem;max-width:720px;}
        .smartfix-hero p {font-size:1.08rem;color:#e1f1f3;margin:0 0 1rem;}
        .hero-pills {display:flex;flex-wrap:wrap;gap:.5rem;}
        .hero-pills span {font-size:.76rem;border:1px solid rgba(255,255,255,.28);background:rgba(255,255,255,.10);padding:.35rem .7rem;border-radius:30px;color:#efffff;}
        .portal-hint {color:#627887;font-size:.85rem;margin:.3rem 0 1rem;}
        .dashboard-welcome {padding:1.5rem 1.8rem;border-radius:22px;background:linear-gradient(110deg,#12384c,#147d7e);color:white;margin-bottom:1.3rem;}
        .dashboard-welcome .welcome-eyebrow {color:#a6e8df;}
        .dashboard-welcome h1 {font-size:1.8rem;color:white;margin:.35rem 0;}
        .dashboard-welcome p {color:#e0f1f1;margin:0;}
        .category-card {background:rgba(255,255,255,.94);border:1px solid #dce8ed;border-radius:17px;padding:1rem .85rem;min-height:150px;margin-bottom:.8rem;box-shadow:0 5px 18px rgba(20,58,76,.045);transition:transform .15s ease,border-color .15s ease;}
        .category-icon {font-size:1.8rem;margin-bottom:.45rem;}
        .category-name {font-weight:800;color:#18394b;font-size:.95rem;}
        .category-desc {font-size:.73rem;line-height:1.4;color:#6c808c;margin-top:.3rem;}
        .mini-feature {height:145px;background:white;border:1px solid #e0e9ee;border-radius:17px;padding:1rem;}
        .mini-feature div {font-size:1.5rem;margin-bottom:.3rem;}
        .mini-feature b {color:#18394b;}
        .mini-feature p {font-size:.78rem;color:#6c808c;line-height:1.4;margin:.35rem 0 0;}
        .verified-label {color:#13856e;font-size:.8rem;font-weight:700;}
        div[data-testid="stForm"] {background:white;border:1px solid #e3ebf0;padding:1.2rem;border-radius:18px;}
        div.stButton>button,div.stFormSubmitButton>button {border-radius:11px;border:0;background:linear-gradient(100deg,#146d78,#168d88);color:white;font-weight:700;min-height:2.55rem;}
        div.stButton>button:disabled {background:#d9e4e8;color:#71838c;}
        div[data-testid="stMetric"] {background:white;border:1px solid #e3ebf0;padding:12px 15px;border-radius:15px;}
        div[data-testid="stTabs"] button {font-weight:650;}
        </style>""",
        unsafe_allow_html=True,
    )
