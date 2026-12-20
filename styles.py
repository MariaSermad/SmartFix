import streamlit as st

# SmartFix theme: warm cream background, dark brown text/buttons, amber accents.
# apply_styles() styles the whole project (landing, customer, technician and admin).
# technician.py injects its own teal CSS later on the page, so the technician overrides below
# use higher specificity (and !important) and are scoped with .stApp:has(.st-key-tech_navbar).
# apply_admin_styles() adds the admin-only pieces (sidebar nav, review cards, tables).

THEME_CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
:root{--ink:#26221F;--muted:#655D52;--line:#E7E1D3;--card:#FFFFFF;--dark:#2F2A26;--dark2:#4A423C;
  --soft:#F7E7B0;--soft-ink:#4D3A00;--gold:#F2C94C;--accent:#B45309;--field:#BDB5A6;
  --amber-bg:#FEF3C7;--amber-ink:#78350F;--ok-bg:#DCFCE7;--ok-ink:#14532D;--red-bg:#FEE2E2;--red-ink:#7F1D1D;
  --shadow:0 6px 20px rgba(38,34,31,.07);}

/* page */
html,body,[class*="css"],.stApp{font-family:'Plus Jakarta Sans','Source Sans 3',system-ui,sans-serif;}
.stApp{background:linear-gradient(160deg,#FAF8F2,#F2EEE3);background-attachment:fixed;color:var(--ink);}
header[data-testid="stHeader"]{background:transparent;}
.block-container{padding-top:1.8rem;padding-bottom:3rem;max-width:1240px;}
.stApp h1,.stApp h2,.stApp h3,.stApp h4{color:var(--ink);letter-spacing:0;}
.stApp [data-testid="stMarkdownContainer"]{color:var(--ink);}
.stApp [data-testid="stCaptionContainer"]{color:var(--muted);}
.stApp a{color:var(--accent);}
.stApp hr{border-color:var(--line);}
.stApp :focus-visible{outline:3px solid var(--accent);outline-offset:2px;}

/* landing hero and dashboard welcome */
.stApp .smartfix-hero{padding:2.5rem 2.7rem;border-radius:28px;color:#fff;background:linear-gradient(135deg,#2F2A26 0%,#4A423C 100%);box-shadow:0 20px 50px rgba(38,34,31,.2);margin-bottom:1.8rem;position:relative;overflow:hidden;}
.smartfix-hero:after{content:'🔧';position:absolute;right:5%;top:12%;font-size:8rem;opacity:.10;transform:rotate(-18deg);}
.hero-kicker,.welcome-eyebrow{font-size:.7rem;letter-spacing:.16em;font-weight:800;color:var(--gold);}
.hero-brand{font-size:2.2rem;font-weight:800;letter-spacing:-.04em;margin:.5rem 0;color:#fff;}
.hero-brand span{color:var(--gold);}
.stApp .smartfix-hero h1{font-size:1.65rem;line-height:1.2;color:#fff;margin:.3rem 0 .6rem;max-width:720px;border-left:5px solid var(--gold);padding-left:16px;}
.stApp .smartfix-hero p{font-size:1.08rem;color:#F1ECDD;margin:0 0 1rem;}
.hero-pills{display:flex;flex-wrap:wrap;gap:.5rem;}
.hero-pills span{font-size:.76rem;border:1px solid rgba(255,255,255,.28);background:rgba(255,255,255,.10);padding:.35rem .7rem;border-radius:30px;color:#fff;}
.portal-hint{color:var(--muted);font-size:.85rem;margin:.3rem 0 1rem;}
.stApp .dashboard-welcome{padding:1.5rem 1.8rem;border-radius:22px;background:linear-gradient(135deg,#2F2A26,#4A423C);color:#fff;margin-bottom:1.3rem;}
.stApp .dashboard-welcome h1{font-size:1.8rem;color:#fff;margin:.35rem 0;}
.stApp .dashboard-welcome p{color:#F1ECDD;margin:0;}

/* customer cards */
.category-card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:1rem .85rem;min-height:150px;margin-bottom:.8rem;box-shadow:var(--shadow);transition:transform .2s ease,box-shadow .2s ease;}
.category-card:hover{transform:translateY(-3px);box-shadow:0 14px 34px rgba(38,34,31,.14);}
.category-icon{font-size:1.8rem;margin-bottom:.45rem;}
.category-name{font-weight:800;color:var(--ink);font-size:.95rem;}
.category-desc{font-size:.73rem;line-height:1.4;color:var(--muted);margin-top:.3rem;}
.mini-feature{height:145px;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:1rem;box-shadow:var(--shadow);}
.mini-feature div{font-size:1.5rem;margin-bottom:.3rem;}
.mini-feature b{color:var(--ink);}
.mini-feature p{font-size:.78rem;color:var(--muted);line-height:1.4;margin:.35rem 0 0;}
.verified-label{color:var(--ok-ink);font-size:.8rem;font-weight:700;}
.stApp span[style*="12877f"]{color:var(--ok-ink)!important;font-weight:600;}

/* forms, inputs, buttons */
.stApp div[data-testid="stForm"]{background:var(--card);border:1px solid var(--line);padding:1.2rem;border-radius:16px;box-shadow:var(--shadow);}
.stApp div[data-testid="stTextInput"] input,.stApp div[data-testid="stNumberInput"] input,.stApp div[data-testid="stTextArea"] textarea,.stApp div[data-baseweb="select"]>div{border-radius:10px!important;border-color:var(--field)!important;background:#fff!important;}
.stApp div[data-testid="stTextInput"] input:focus,.stApp div[data-testid="stNumberInput"] input:focus,.stApp div[data-testid="stTextArea"] textarea:focus{border-color:var(--accent)!important;box-shadow:0 0 0 2px rgba(180,83,9,.15)!important;}
.stApp div[data-testid="stFileUploaderDropzone"]{background:#fff;border:2px dashed var(--field);border-radius:12px;}
.stApp div.stButton>button,.stApp div.stFormSubmitButton>button,.stApp div.stDownloadButton>button{min-height:2.7rem;border-radius:12px!important;border:1px solid transparent!important;background:linear-gradient(90deg,var(--dark),var(--dark2))!important;color:#fff!important;-webkit-text-fill-color:#fff!important;font-weight:700!important;box-shadow:0 6px 16px rgba(38,34,31,.22)!important;transition:transform .12s ease,filter .12s ease;}
.stApp div.stButton>button *,.stApp div.stFormSubmitButton>button *,.stApp div.stDownloadButton>button *{color:#fff!important;-webkit-text-fill-color:#fff!important;fill:#fff!important;}
.stApp div.stButton>button:hover,.stApp div.stFormSubmitButton>button:hover,.stApp div.stDownloadButton>button:hover{filter:brightness(1.25);border-color:transparent!important;transform:translateY(-1px);}
.stApp div.stButton>button:disabled{background:#E5E1D6!important;color:#8A8274!important;box-shadow:none!important;filter:none;transform:none;cursor:not-allowed;}
.stApp div.stButton>button:disabled *{color:#8A8274!important;-webkit-text-fill-color:#8A8274!important;}

/* choices: checkboxes, multiselect tags, radio used as navigation */
.stApp label[data-baseweb="checkbox"]:has(input:checked)>span:first-child{background-color:var(--dark2)!important;border-color:var(--dark2)!important;}
.stApp span[data-baseweb="tag"]{background:var(--soft)!important;color:var(--soft-ink)!important;}
.stApp span[data-baseweb="tag"] *{color:var(--soft-ink)!important;}
[data-testid="stMain"] div[data-testid="stRadio"] div[role="radiogroup"]{gap:.4rem;flex-wrap:wrap;}
[data-testid="stMain"] div[data-testid="stRadio"] label[data-baseweb="radio"]{background:#fff;border:1px solid var(--line);border-radius:10px;padding:.5rem 1rem;margin:0;cursor:pointer;transition:background .15s ease;}
[data-testid="stMain"] div[data-testid="stRadio"] label[data-baseweb="radio"]>div:first-child{display:none;}
[data-testid="stMain"] div[data-testid="stRadio"] label[data-baseweb="radio"] p{font-weight:600;margin:0;color:var(--ink);}
[data-testid="stMain"] div[data-testid="stRadio"] label[data-baseweb="radio"]:hover{background:#F1ECDD;}
[data-testid="stMain"] div[data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked){background:var(--soft);border-color:#E0C45C;}
[data-testid="stMain"] div[data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) p{color:var(--soft-ink);}

/* tabs */
.stApp div[data-testid="stTabs"] button{font-weight:650;color:var(--muted);}
.stApp div[data-testid="stTabs"] button[aria-selected="true"]{color:var(--soft-ink);}
.stApp div[data-baseweb="tab-highlight"]{background-color:var(--accent)!important;}

/* metrics, containers, alerts */
.stApp div[data-testid="stMetric"]{background:var(--card);border:1px solid var(--line);border-top:3px solid var(--accent);padding:12px 15px;border-radius:15px;box-shadow:var(--shadow);}
.stApp div[data-testid="stMetricLabel"] p{color:var(--muted)!important;font-weight:600;}
.stApp div[data-testid="stMetricValue"]{color:var(--ink)!important;font-weight:700;}
.stApp div[data-testid="stVerticalBlockBorderWrapper"]{background:var(--card)!important;border:1px solid var(--line)!important;border-radius:16px!important;box-shadow:var(--shadow);}
.stApp div[data-testid="stAlert"]{border-radius:13px;background:#fff!important;border:1px solid var(--line)!important;}
.stApp div[data-testid="stAlert"] p{color:var(--ink)!important;}
.stApp div[data-testid="stExpander"]{background:#fff;border:1px solid var(--line);border-radius:14px;}

/* sidebar (customer and admin) */
.stApp section[data-testid="stSidebar"]{background:rgba(255,255,255,.78);backdrop-filter:blur(12px);border-right:1px solid var(--line);}
.stApp section[data-testid="stSidebar"] h1{font-size:1.9rem;font-weight:700;}
.stApp section[data-testid="stSidebar"] div.stButton>button{background:#26221F!important;box-shadow:none!important;}
.stApp section[data-testid="stSidebar"] div.stButton>button:hover{background:#3A342F!important;filter:none;}

/* technician portal: recolour the teal CSS that technician.py injects (scoped to that portal) */
.stApp:has(.st-key-tech_navbar) h1,.stApp:has(.st-key-tech_navbar) h2,.stApp:has(.st-key-tech_navbar) h3{color:var(--ink)!important;}
.stApp:has(.st-key-tech_navbar) p,.stApp:has(.st-key-tech_navbar) [data-testid="stMarkdownContainer"]{color:var(--ink);}
.stApp:has(.st-key-tech_navbar) .st-key-tech_navbar{background:rgba(255,255,255,.95)!important;border:1px solid var(--line)!important;box-shadow:0 5px 18px rgba(38,34,31,.09)!important;}
.stApp:has(.st-key-tech_navbar) .tech-avatar{background:linear-gradient(145deg,#2F2A26,#4A423C)!important;box-shadow:0 3px 9px rgba(38,34,31,.2)!important;}
.stApp:has(.st-key-tech_navbar) .tech-account-name{color:var(--ink)!important;}
.stApp:has(.st-key-tech_navbar) .tech-account-label{color:var(--muted)!important;}
.stApp:has(.st-key-tech_navbar) .st-key-tech_navbar button{background:#26221F!important;border:1px solid #26221F!important;box-shadow:none!important;}
.stApp:has(.st-key-tech_navbar) .st-key-tech_navbar button:hover{background:#3A342F!important;border-color:#3A342F!important;}
.stApp:has(.st-key-tech_navbar) .tech-status,.stApp:has(.st-key-tech_navbar) .tech-case-status{border:1px solid #86EFAC!important;background:var(--ok-bg)!important;color:var(--ok-ink)!important;}
.stApp:has(.st-key-tech_navbar) .tech-section-title{color:var(--ink)!important;}
.stApp:has(.st-key-tech_navbar) .tech-section-subtitle{color:var(--muted)!important;}
.stApp:has(.st-key-tech_navbar) [class*="st-key-tech_empty_state"]{border:1px solid var(--line)!important;box-shadow:var(--shadow)!important;}
.stApp:has(.st-key-tech_navbar) .tech-empty-state{color:var(--muted)!important;}
.stApp:has(.st-key-tech_navbar) [class*="st-key-tech_card_"]{border:1px solid var(--line)!important;box-shadow:var(--shadow)!important;}
.stApp:has(.st-key-tech_navbar) [class*="st-key-tech_card_"]:hover{box-shadow:0 14px 34px rgba(38,34,31,.14)!important;}
.stApp:has(.st-key-tech_navbar) div[data-testid="stVerticalBlockBorderWrapper"]{border:1px solid var(--line)!important;}
.stApp:has(.st-key-tech_navbar) div[data-testid="stVerticalBlockBorderWrapper"]:hover{border-color:#D8CFBA!important;box-shadow:0 14px 34px rgba(38,34,31,.14)!important;}
.stApp:has(.st-key-tech_navbar) div[data-testid="stTabs"] [role="tablist"]{border:1px solid var(--line)!important;box-shadow:var(--shadow)!important;}
.stApp:has(.st-key-tech_navbar) div[data-testid="stTabs"] [role="tab"]{color:var(--muted)!important;}
.stApp:has(.st-key-tech_navbar) div[data-testid="stTabs"] [role="tab"]:hover{background:#F1ECDD!important;color:var(--ink)!important;}
.stApp:has(.st-key-tech_navbar) div[data-testid="stTabs"] [role="tab"][aria-selected="true"]{color:var(--soft-ink)!important;background:var(--soft)!important;border-color:#E0C45C!important;}
.stApp:has(.st-key-tech_navbar) div[data-testid="stTabs"] [role="tab"]:focus-visible{outline:2px solid var(--accent)!important;}
.stApp:has(.st-key-tech_navbar) div[data-baseweb="tab-highlight"]{display:none;}
.stApp:has(.st-key-tech_navbar) div[data-testid="stMetric"]{border:1px solid var(--line)!important;border-top:3px solid var(--accent)!important;background:linear-gradient(145deg,#fff,#FBF9F3)!important;box-shadow:var(--shadow)!important;}
.stApp:has(.st-key-tech_navbar) div[data-testid="stMetricLabel"]{color:var(--muted)!important;}
.stApp:has(.st-key-tech_navbar) div[data-testid="stMetricValue"]{color:var(--ink)!important;}
.stApp:has(.st-key-tech_navbar) div[data-testid="stForm"]{border:1px solid var(--line)!important;box-shadow:var(--shadow)!important;}
.stApp:has(.st-key-tech_navbar) div[data-testid="stForm"] label{color:var(--muted)!important;}
.stApp:has(.st-key-tech_navbar) div[data-testid="stTextInput"] input:focus,.stApp:has(.st-key-tech_navbar) div[data-testid="stNumberInput"] input:focus,.stApp:has(.st-key-tech_navbar) div[data-testid="stTextArea"] textarea:focus{border-color:var(--accent)!important;box-shadow:0 0 0 2px rgba(180,83,9,.15)!important;}
.stApp:has(.st-key-tech_navbar) div[data-testid="stTextInput"] input,.stApp:has(.st-key-tech_navbar) div[data-testid="stNumberInput"] input,.stApp:has(.st-key-tech_navbar) div[data-testid="stTextArea"] textarea{border-color:var(--field)!important;background:#fff!important;}
.stApp:has(.st-key-tech_navbar) div[data-testid="stAlert"] p{color:var(--ink)!important;}

@media(prefers-reduced-motion:reduce){*{transition:none!important;}}
</style>"""


def apply_styles():
    st.markdown(THEME_CSS, unsafe_allow_html=True)


def apply_admin_styles():
    """Admin-only pieces on top of apply_styles(): sidebar nav links, review cards, badges, banners and tables."""
    st.markdown(
        """<style>
        .muted{color:var(--muted)!important;font-size:.95rem;margin:0;}
        .section-title{margin:28px 0 14px;font-size:1.2rem;font-weight:700;}
        .block-container{max-width:1200px;padding:2.2rem 3rem 3rem!important;}

        /* page heading */
        .sf-head{display:flex;justify-content:space-between;align-items:flex-start;gap:16px;margin-bottom:20px;}
        .sf-head h1{font-size:clamp(1.6rem,3vw,2rem)!important;line-height:1.2!important;margin:0 0 6px!important;padding:0!important;font-weight:700!important;}
        .sf-head p{margin:0;}

        /* sidebar: app.py gives brand, name, role and Sign out; admin adds the nav between them */
        [data-testid="stSidebarUserContent"] [data-testid="stVerticalBlock"]>*:nth-child(n+4){order:2;}
        [data-testid="stSidebarUserContent"] [data-testid="stVerticalBlock"]>*:nth-child(4){border-top:1px solid var(--line);padding-top:14px;margin-top:10px;}
        [data-testid="stSidebarUserContent"] [data-testid="stVerticalBlock"]>[class*="st-key-admin_nav"]{order:1;border-top:0;padding-top:0;margin-top:0;}
        .st-key-admin_nav div[role="radiogroup"]{display:flex;flex-direction:column;gap:4px;}
        .st-key-admin_nav label[data-baseweb="radio"]{margin:0;padding:10px 14px;border-radius:10px;width:100%;cursor:pointer;}
        .st-key-admin_nav label[data-baseweb="radio"]>div:first-child{display:none;}
        .st-key-admin_nav label[data-baseweb="radio"] p{font-weight:600;color:var(--ink);margin:0;}
        .st-key-admin_nav label[data-baseweb="radio"]:hover{background:#F1ECDD;}
        .st-key-admin_nav label[data-baseweb="radio"]:has(input:checked){background:var(--soft);}
        .st-key-admin_nav label[data-baseweb="radio"]:has(input:checked) p{color:var(--soft-ink);}

        /* outline buttons (Reject, Return to pending, downloads) */
        .stApp [class*="st-key-reject_"] button,.stApp [class*="st-key-pending_"] button,.stApp div.stDownloadButton>button{background:#fff!important;border:1px solid var(--dark)!important;box-shadow:none!important;}
        .stApp [class*="st-key-reject_"] button *,.stApp [class*="st-key-pending_"] button *,.stApp div.stDownloadButton>button *{color:var(--dark)!important;-webkit-text-fill-color:var(--dark)!important;}

        /* review cards */
        [class*="st-key-admin_checks_"]{border:1px solid var(--line);border-radius:12px;padding:12px 14px;gap:.5rem;}
        .checks-legend{font-weight:700;font-size:.9rem;margin:0;}
        [class*="st-key-admin_return"]{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px 18px;box-shadow:var(--shadow);margin-top:16px;}
        div[data-testid="stImage"] img{max-height:220px;width:auto;max-width:100%;border-radius:10px;border:1px solid var(--line);}
        .card-top{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:4px;}
        .card-top strong{font-size:1.1rem;}
        .details{margin:0;}
        .details div{display:flex;justify-content:space-between;gap:16px;padding:8px 0;border-top:1px solid var(--line);font-size:.95rem;}
        .details dt{color:var(--muted);}
        .details dd{margin:0;font-weight:600;text-align:right;overflow-wrap:anywhere;}

        /* badges and banners */
        .badge{font-size:.78rem;font-weight:600;padding:4px 10px;border-radius:99px;white-space:nowrap;}
        .b-green{background:var(--ok-bg);color:var(--ok-ink);}
        .b-amber{background:var(--amber-bg);color:var(--amber-ink);}
        .b-gray{background:#E5E7EB;color:#374151;}
        .b-red{background:var(--red-bg);color:var(--red-ink);}
        .banner{border-radius:12px;padding:12px 14px;font-size:.95rem;margin:12px 0;}
        .banner.ok{background:var(--ok-bg);color:var(--ok-ink);}
        .banner.warn{background:var(--amber-bg);border:1px solid var(--accent);color:var(--amber-ink);}

        /* tables */
        .table-wrap{overflow-x:auto;background:#fff;border:1px solid var(--line);border-radius:16px;box-shadow:var(--shadow);}
        .table-wrap table{width:100%;border-collapse:collapse;min-width:640px;font-size:.95rem;}
        .table-wrap th{background:#F3EFE4;text-align:left;font-size:.85rem;color:var(--muted);}
        .table-wrap th,.table-wrap td{padding:12px 16px;border-top:1px solid var(--line);color:var(--ink);}
        .table-wrap thead th{border-top:0;}

        @media(max-width:900px){.block-container{padding:1.5rem 1.25rem 2.5rem!important;}}
        @media(max-width:640px){.sf-head{flex-direction:column;}}
        </style>""",
        unsafe_allow_html=True,
    )