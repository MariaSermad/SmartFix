import hashlib, hmac, secrets
from pathlib import Path
import streamlit as st
from database import get_user_by_email

ITERATIONS = 260_000
UPLOAD_DIR = Path("private_uploads")

def hash_password(password):
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERATIONS)
    return f"pbkdf2_sha256${ITERATIONS}${salt.hex()}${digest.hex()}"

def verify_password(password, stored):
    try:
        algo, iterations, salt, digest = stored.split("$")
        if algo != "pbkdf2_sha256": return False
        check = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), int(iterations)).hex()
        return hmac.compare_digest(check, digest)
    except Exception:
        return False

def authenticate(email,password,role):
    user = get_user_by_email(email)
    return user if user and user["role"] == role and verify_password(password,user["password_hash"]) else None

def start_session(user):
    st.session_state["user"] = {k:user[k] for k in ("id","full_name","email","role")}

def logout():
    for key in list(st.session_state.keys()): del st.session_state[key]

def require_role(user,role):
    if not user or user.get("role") != role:
        st.error("You do not have permission to view this page.")
        st.stop()

def save_verification_document(upload):
    if upload is None: raise ValueError("Please upload a verification document.")
    suffix = Path(upload.name).suffix.lower()
    if suffix not in {".pdf",".png",".jpg",".jpeg"}: raise ValueError("Upload PDF, PNG or JPG only.")
    data = upload.getvalue()
    if len(data) > 5*1024*1024: raise ValueError("Maximum file size is 5 MB.")
    UPLOAD_DIR.mkdir(parents=True,exist_ok=True)
    name = f"tech_{secrets.token_hex(12)}{suffix}"
    dest = UPLOAD_DIR/name
    dest.write_bytes(data)
    return str(dest), upload.name
