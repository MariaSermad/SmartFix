import streamlit as st

def apply_styles():
    st.markdown("""<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
    html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
    .stApp{background:radial-gradient(circle at 8% 0%,rgba(26,156,150,.12),transparent 28%),linear-gradient(180deg,#f5f8fc,#eef3f8);color:#172b3a}
    .block-container{padding-top:2rem;max-width:1180px}
    .hero{padding:2.4rem;border-radius:26px;color:white;background:linear-gradient(120deg,#102d46,#15566b 58%,#168d88);box-shadow:0 18px 45px rgba(15,48,70,.16);margin-bottom:1.8rem}
    .hero .kicker{font-size:.72rem;letter-spacing:.19em;font-weight:800;color:#9ce8dd}.hero h1{font-size:3rem;margin:.5rem 0;color:white}.hero h1 span{color:#8de0d4}.hero p{font-size:1.1rem;color:#e5f2f5;margin-bottom:.7rem}.hero small{color:#c2e1e5}
    div[data-testid="stForm"]{background:white;border:1px solid #e3ebf0;padding:1.2rem;border-radius:18px}
    div.stButton>button,div.stFormSubmitButton>button{border-radius:11px;border:0;background:linear-gradient(100deg,#146d78,#168d88);color:white;font-weight:700;min-height:2.6rem}
    div[data-testid="stMetric"]{background:white;border:1px solid #e3ebf0;padding:14px 16px;border-radius:16px}
    </style>""",unsafe_allow_html=True)
