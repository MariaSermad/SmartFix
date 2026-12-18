# SmartFix – Smart Repair & Maintenance Marketplace

SmartFix is a Streamlit hackathon prototype with three role portals: Customer, Technician and Admin.

## Current milestone
- Role-based sign-in and customer/technician registration.
- Admin review of technician verification applications.
- Customer marketplace dashboard with repair categories and navigation tabs for repair history, warranty, technicians, appointments and profile.
- Verified technician directory backed by the SQLite database.
- Initial database tables for repair requests, warranties, appointments and quotations.
- Groq client helper retained for the upcoming AI Repair Assistant milestone.

Some customer sections are intentionally marked as coming soon. They are interface foundations, not yet complete workflows. AI diagnosis, document extraction, chat, booking and quotation submission will be connected in subsequent milestones.

## Run locally
```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate
pip install -r requirements.txt
```
Create a `.env` file based on `.env.example`, then run:
```bash
streamlit run app.py
```

## Streamlit Cloud secrets
Add `GROQ_API_KEY`, `GROQ_MODEL`, `FIXBRIDGE_ADMIN_EMAIL`, and `FIXBRIDGE_ADMIN_PASSWORD` under app Settings → Secrets. Never commit API keys or passwords to GitHub.

## SQLite and hackathon sharing
The app creates its SQLite database at runtime. For judging, provide the schema/code and, if useful, a separate anonymized demo database containing synthetic records. Do not publish a live database containing real customer information, password hashes, technician verification documents, or other private data. SQLite is suitable for a local demo; use hosted persistent storage for a multi-user deployed service.

## Suggested GitHub update
Upload/replace the files from this folder in your existing repository. Keep your Streamlit app's main file set to `app.py`. After pushing to the connected branch, Streamlit Cloud should redeploy automatically.
