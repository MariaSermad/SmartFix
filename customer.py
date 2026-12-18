import streamlit as st
from auth import authenticate, hash_password, start_session, require_role
from database import create_customer, get_user_by_email, list_technicians

CATEGORIES = [
    ("Cars", "🚗", "Vehicle inspection, servicing and repairs"),
    ("Bikes", "🏍️", "Motorcycle and bike maintenance"),
    ("Home appliances", "🏠", "Fridges, washing machines and more"),
    ("Plumbing", "🚰", "Leaks, taps, pipes and water systems"),
    ("Electrical", "💡", "Household electrical troubleshooting"),
    ("Electronics", "📱", "TVs, computers and other devices"),
    ("Generators & pumps", "⚙️", "Power backup and water pumps"),
    ("Air conditioning", "❄️", "AC servicing and cooling issues"),
]


def render_auth():
    st.subheader("Customer access")
    login, signup = st.tabs(["Sign in", "Create account"])
    with login:
        with st.form("customer_login"):
            email = st.text_input("Email address")
            pw = st.text_input("Password", type="password")
            go = st.form_submit_button("Sign in to SmartFix", use_container_width=True)
        if go:
            user = authenticate(email, pw, "customer")
            if user:
                start_session(user)
                st.rerun()
            else:
                st.error("Incorrect email, password or account type.")
    with signup:
        with st.form("customer_signup"):
            name = st.text_input("Full name")
            email = st.text_input("Email", key="cu_email")
            pw = st.text_input("Create password", type="password", key="cu_pw")
            confirm = st.text_input("Confirm password", type="password")
            consent = st.checkbox("I confirm that the information provided is accurate.")
            go = st.form_submit_button("Create customer account", use_container_width=True)
        if go:
            if not name.strip() or not email.strip() or not pw:
                st.error("Please complete all fields.")
            elif "@" not in email or len(pw) < 8:
                st.error("Enter a valid email and a password of at least 8 characters.")
            elif pw != confirm:
                st.error("Passwords do not match.")
            elif not consent:
                st.error("Please confirm your details.")
            elif get_user_by_email(email):
                st.error("This email is already registered.")
            else:
                try:
                    create_customer(name.strip(), email.strip(), hash_password(pw))
                    st.success("Your SmartFix account has been created. Please sign in.")
                except Exception:
                    st.error("We could not create your account. Please try again.")


def _category_cards():
    st.markdown("#### Explore repair categories")
    cols = st.columns(4)
    for index, (name, emoji, description) in enumerate(CATEGORIES):
        with cols[index % 4]:
            st.markdown(
                f'''<div class="category-card"><div class="category-icon">{emoji}</div><div class="category-name">{name}</div><div class="category-desc">{description}</div></div>''',
                unsafe_allow_html=True,
            )


def _technician_directory():
    st.subheader("Verified technicians")
    technicians = list_technicians("verified")
    if not technicians:
        st.info("Verified technician profiles will appear here once approved by the SmartFix admin.")
        return
    for tech in technicians:
        with st.container(border=True):
            left, right = st.columns([3, 1])
            with left:
                st.markdown(f"**{tech['full_name']}**  ·  <span class='verified-label'>✓ Verified</span>", unsafe_allow_html=True)
                st.write(f"{tech['categories']} · {tech['city']} · {tech['experience_years']} years' experience")
                st.caption(tech.get("bio") or "Professional repair service provider")
            with right:
                st.metric("Visit fee", f"PKR {tech['visit_fee']:,.0f}")
                st.caption(tech["service_area"])


def render_dashboard(user):
    require_role(user, "customer")
    first_name = user["full_name"].split()[0]
    st.markdown(
        f'''<div class="dashboard-welcome"><div class="welcome-eyebrow">CUSTOMER WORKSPACE</div><h1>Hello, {first_name} 👋</h1><p>What needs fixing today? Find help, understand your repair and stay in control.</p></div>''',
        unsafe_allow_html=True,
    )
    overview, history, warranty, technicians, appointments, profile = st.tabs(
        ["🏠 Overview", "🧾 Repair history", "🛡️ Warranty", "🧰 Technicians", "📅 Appointments", "👤 Profile"]
    )

    with overview:
        _category_cards()
        st.markdown("### Start a repair request")
        with st.container(border=True):
            st.markdown("**Tell us what needs attention**")
            category_names = [item[0] for item in CATEGORIES]
            selected_category = st.selectbox("Service category", category_names, key="repair_category")
            issue = st.text_area(
                "Describe the problem",
                placeholder="Example: My refrigerator is running but it is not cooling properly...",
                height=110,
                key="repair_issue",
            )
            st.caption("The AI Repair Assistant will guide you through relevant questions before recommending next steps.")
            st.button("Continue to AI Repair Assistant", use_container_width=True, disabled=True, help="AI diagnosis is the next feature being connected.")
            st.caption(f"Selected category: {selected_category}. AI diagnosis will be enabled in the next development step.")
        st.markdown("### Your SmartFix services")
        a, b, c = st.columns(3)
        a.markdown("<div class='mini-feature'><div>🧠</div><b>AI repair guidance</b><p>Understand possible faults before arranging a repair.</p></div>", unsafe_allow_html=True)
        b.markdown("<div class='mini-feature'><div>🛡️</div><b>Warranty awareness</b><p>Check warranty information before choosing a repair route.</p></div>", unsafe_allow_html=True)
        c.markdown("<div class='mini-feature'><div>💬</div><b>Transparent choices</b><p>Compare technician profiles and repair quotations.</p></div>", unsafe_allow_html=True)

    with history:
        st.subheader("Repair history")
        st.info("Your completed and ongoing repair requests will be listed here. No repair records are available yet.")

    with warranty:
        st.subheader("Warranty protection")
        st.write("Check whether a product may still be covered before arranging an independent repair.")
        st.file_uploader("Upload a warranty card or purchase receipt", type=["pdf", "png", "jpg", "jpeg"], disabled=True, help="Secure warranty document processing will be enabled in a later milestone.")
        st.caption("Document analysis and secure storage are not active in this version. Avoid uploading real personal documents to this demo.")

    with technicians:
        _technician_directory()

    with appointments:
        st.subheader("Appointments")
        st.info("Your booked technician visits will appear here once appointment booking is implemented.")

    with profile:
        st.subheader("Your account")
        st.write(f"**Name:** {user['full_name']}")
        st.write(f"**Email:** {user['email']}")
        st.caption("Profile editing will be added in a later update.")
