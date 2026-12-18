import os, sqlite3
from pathlib import Path
from datetime import datetime, timezone
DB_PATH = Path(os.getenv("FIXBRIDGE_DB_PATH", "fixbridge.db"))

def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    return conn

def initialize_database():
    with get_connection() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users(
          id INTEGER PRIMARY KEY AUTOINCREMENT, full_name TEXT NOT NULL,
          email TEXT NOT NULL UNIQUE COLLATE NOCASE, password_hash TEXT NOT NULL,
          role TEXT NOT NULL CHECK(role IN ('customer','technician','admin')),
          created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS technician_profiles(
          user_id INTEGER PRIMARY KEY, phone TEXT NOT NULL, city TEXT NOT NULL,
          service_area TEXT NOT NULL, categories TEXT NOT NULL,
          experience_years INTEGER NOT NULL DEFAULT 0, bio TEXT DEFAULT '',
          visit_fee REAL DEFAULT 0, document_path TEXT, document_original_name TEXT,
          verification_status TEXT NOT NULL DEFAULT 'pending'
            CHECK(verification_status IN ('pending','verified','rejected')),
          admin_note TEXT DEFAULT '', submitted_at TEXT NOT NULL,
          FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE);
        CREATE TABLE IF NOT EXISTS audit_log(
          id INTEGER PRIMARY KEY AUTOINCREMENT, actor_user_id INTEGER,
          action TEXT NOT NULL, target_user_id INTEGER, details TEXT DEFAULT '',
          created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS repair_requests(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          customer_id INTEGER NOT NULL,
          category TEXT NOT NULL,
          issue_description TEXT NOT NULL,
          status TEXT NOT NULL DEFAULT 'open',
          created_at TEXT NOT NULL,
          FOREIGN KEY(customer_id) REFERENCES users(id) ON DELETE CASCADE);
        CREATE TABLE IF NOT EXISTS warranties(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          customer_id INTEGER NOT NULL,
          product_name TEXT DEFAULT '',
          purchase_date TEXT DEFAULT '',
          warranty_end_date TEXT DEFAULT '',
          document_path TEXT,
          created_at TEXT NOT NULL,
          FOREIGN KEY(customer_id) REFERENCES users(id) ON DELETE CASCADE);
        CREATE TABLE IF NOT EXISTS appointments(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          repair_request_id INTEGER NOT NULL,
          technician_id INTEGER NOT NULL,
          scheduled_at TEXT NOT NULL,
          status TEXT NOT NULL DEFAULT 'requested',
          created_at TEXT NOT NULL,
          FOREIGN KEY(repair_request_id) REFERENCES repair_requests(id) ON DELETE CASCADE,
          FOREIGN KEY(technician_id) REFERENCES users(id) ON DELETE CASCADE);
        CREATE TABLE IF NOT EXISTS quotations(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          repair_request_id INTEGER NOT NULL,
          technician_id INTEGER NOT NULL,
          labor_cost REAL NOT NULL DEFAULT 0,
          parts_cost REAL NOT NULL DEFAULT 0,
          other_cost REAL NOT NULL DEFAULT 0,
          notes TEXT DEFAULT '',
          status TEXT NOT NULL DEFAULT 'submitted',
          created_at TEXT NOT NULL,
          FOREIGN KEY(repair_request_id) REFERENCES repair_requests(id) ON DELETE CASCADE,
          FOREIGN KEY(technician_id) REFERENCES users(id) ON DELETE CASCADE);
        """)

def create_default_admin():
    email = os.getenv("FIXBRIDGE_ADMIN_EMAIL", "").strip().lower()
    password = os.getenv("FIXBRIDGE_ADMIN_PASSWORD", "")
    if not email or not password:
        return False
    with get_connection() as c:
        if c.execute("SELECT id FROM users WHERE email=?", (email,)).fetchone():
            return True
        from auth import hash_password
        c.execute("INSERT INTO users(full_name,email,password_hash,role,created_at) VALUES(?,?,?,?,?)",
                  ("FixBridge Administrator", email, hash_password(password), "admin", datetime.now(timezone.utc).isoformat()))
    return True

def create_customer(name, email, pw_hash):
    with get_connection() as c:
        cur = c.execute("INSERT INTO users(full_name,email,password_hash,role,created_at) VALUES(?,?,?,?,?)",
                        (name, email.lower(), pw_hash, "customer", datetime.now(timezone.utc).isoformat()))
        return cur.lastrowid

def create_technician(name,email,pw_hash,phone,city,area,categories,years,bio,fee,path,original):
    with get_connection() as c:
        cur = c.execute("INSERT INTO users(full_name,email,password_hash,role,created_at) VALUES(?,?,?,?,?)",
                        (name,email.lower(),pw_hash,"technician",datetime.now(timezone.utc).isoformat()))
        uid = cur.lastrowid
        c.execute("""INSERT INTO technician_profiles(user_id,phone,city,service_area,categories,experience_years,bio,visit_fee,document_path,document_original_name,verification_status,submitted_at)
                     VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",
                  (uid,phone,city,area,categories,years,bio,fee,path,original,"pending",datetime.now(timezone.utc).isoformat()))
        return uid

def get_user_by_email(email):
    with get_connection() as c:
        r = c.execute("SELECT * FROM users WHERE email=? COLLATE NOCASE", (email.strip(),)).fetchone()
        return dict(r) if r else None

def get_technician_profile(uid):
    with get_connection() as c:
        r = c.execute("SELECT * FROM technician_profiles WHERE user_id=?", (uid,)).fetchone()
        return dict(r) if r else None

def list_technicians(status=None):
    q = "SELECT u.id,u.full_name,u.email,p.* FROM users u JOIN technician_profiles p ON p.user_id=u.id"
    args = ()
    if status:
        q += " WHERE p.verification_status=?"
        args = (status,)
    q += " ORDER BY p.submitted_at DESC"
    with get_connection() as c:
        return [dict(r) for r in c.execute(q,args).fetchall()]

def set_technician_status(admin_id,uid,status,note=""):
    if status not in {"verified","rejected","pending"}:
        raise ValueError("Invalid status")
    now = datetime.now(timezone.utc).isoformat()
    with get_connection() as c:
        c.execute("UPDATE technician_profiles SET verification_status=?,admin_note=? WHERE user_id=?",(status,note,uid))
        c.execute("INSERT INTO audit_log(actor_user_id,action,target_user_id,details,created_at) VALUES(?,?,?,?,?)",
                  (admin_id,f"technician_{status}",uid,note,now))

def count_users(role=None):
    with get_connection() as c:
        r = c.execute("SELECT COUNT(*) n FROM users" + (" WHERE role=?" if role else ""), (role,) if role else ()).fetchone()
        return r["n"]

def count_technicians(status=None):
    with get_connection() as c:
        r = c.execute("SELECT COUNT(*) n FROM technician_profiles" + (" WHERE verification_status=?" if status else ""), (status,) if status else ()).fetchone()
        return r["n"]
