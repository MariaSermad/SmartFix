# FixBridge AI — Milestone 1

Role-based Streamlit starter: customer signup/sign-in, technician registration with verification-document upload, and admin review/approval.

## Run locally (Windows PowerShell)
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env and add your own Groq key and a strong admin password
streamlit run app.py
```

## Test
1. Register a customer, then sign in.
2. Sign out; register a technician and upload a sample PDF/JPG/PNG credential.
3. Sign in as admin using credentials in `.env`; approve/reject the application.
4. Sign in as technician and check the verification status.

Never commit `.env`, API keys, `fixbridge.db` or uploaded documents. This is a hackathon prototype, not production authentication or identity verification. Local SQLite and uploaded files are not durable secure cloud storage.

## Push to GitHub
```bash
git init
git add .
git commit -m "Initial FixBridge AI role-based starter"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/FixBridge-AI.git
git push -u origin main
```

Groq quickstart: https://console.groq.com/docs/quickstart
Streamlit navigation: https://docs.streamlit.io/develop/concepts/multipage-apps/page-and-navigation
