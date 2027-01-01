# Architecture
Stdlib-only Python, clean module per tool = future Rust crate boundary.
- `src/omniwarden/db.py` SQLite storage, audit log, evidence, generic records
- `auth.py` PBKDF2 password hashing, one-time first-admin bootstrap, hashed session tokens, admin/operator password reset
- `approvals.py` approval queue with separation of duties (requester cannot self-approve)
- `models.py` stable data contracts (RiskResult, Finding) — JSON field names are the API contract
- `tools/*.py` the 10 tools; pure functions where possible, persistence via db helpers
- `web.py` stdlib http.server hub + JSON API, loopback default, /health, optional bearer auth
- `cli.py` operator CLI; `seed.py` fictional labeled demo data
Data flow: intake -> risk/flag scoring -> evidence log -> approval queue -> human decision -> audit log. No tool auto-executes a consequential action.
