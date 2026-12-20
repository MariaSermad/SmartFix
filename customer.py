        st.success(f"You selected {selected_tech['full_name']}.")
        st.write(f"**Phone:** {selected_tech.get('phone') or 'Not provided'}")
        st.write(f"**Service area:** {selected_tech.get('service_area') or 'Not specified'}")
        st.caption("Contact details are shown from the technician's SmartFix profile. Confirm the final quotation and appointment directly before any repair work begins. Appointment booking will be connected in the next development step.")


def _render_appointments(user):
    st.subheader("📅 Your appointments")
    records = _get_appointments(user["id"])
    if not records:
        st.info("You do not have any appointments yet. Appointment booking will become available when the booking workflow is connected.")
        return
    for appointment in records:
        with st.container(border=True):
            st.markdown(f"**Appointment #{appointment['id']} · {appointment['category']}**")
            st.write(f"Technician: {appointment['technician_name']}")
            st.write(f"Scheduled: {appointment['scheduled_at']}")
            st.caption(f"Status: {(appointment.get('status') or 'requested').replace('_', ' ').title()}")
            st.write(appointment["issue_description"])


def _render_profile(user):
    st.subheader("👤 Your SmartFix profile")
    st.write(f"**Full name:** {user['full_name']}")
    st.write(f"**Email:** {user['email']}")
    st.caption("Your account details are currently read-only. Profile editing can be added in a later update.")


# -----------------------------------------------------------------------------
# Main dashboard
# -----------------------------------------------------------------------------

def render_dashboard(user):
    require_role(user, "customer")
    _ensure_customer_tables()

    # Widget state must be assigned before st.radio is created in this run.
    pending_section = st.session_state.pop("pending_customer_navigation", None)
    if pending_section:
        st.session_state["customer_navigation"] = pending_section
        st.session_state["customer_section"] = pending_section
