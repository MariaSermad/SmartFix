"""SmartFix customer portal: accounts, AI repair guidance and marketplace tools."""

from datetime import date, datetime, timezone
import html
import sqlite3

import streamlit as st

from auth import authenticate, hash_password, start_session, require_role
from database import (
    create_customer,
    get_user_by_email,
    get_connection,
    list_technicians,
)
from groq_client import ask_groq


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
CATEGORY_NAMES = [item[0] for item in CATEGORIES]

AI_SYSTEM_PROMPT = """You are SmartFix's AI Repair Assistant, helping customers understand repair and
maintenance problems before they hire a technician.
