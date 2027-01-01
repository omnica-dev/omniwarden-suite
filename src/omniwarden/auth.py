"""Local admin auth. First-admin bootstrap is explicit; no default credentials.
Account recovery is intentionally NOT self-service in v0.1: an existing admin resets
passwords, or the operator with filesystem access runs the CLI reset (see SECURITY.md)."""
import hashlib, hmac, secrets, datetime
from .db import now, audit
def hash_password(pw,salt=None):
    salt=salt or secrets.token_hex(16)
    dk=hashlib.pbkdf2_hmac("sha256",pw.encode(),bytes.fromhex(salt),200_000)
    return f"pbkdf2${salt}${dk.hex()}"
def verify_password(pw,stored):
    try:
        _,salt,hexd=stored.split("$"); return hmac.compare_digest(hash_password(pw,salt).split("$")[2],hexd)
    except Exception: return False
def bootstrap_admin(c,username,password):
    if c.execute("SELECT COUNT(*) FROM users").fetchone()[0]: raise ValueError("admin already exists; bootstrap is one-time")
    if len(password)<12: raise ValueError("password must be at least 12 characters")
    c.execute("INSERT INTO users(username,password_hash,role,created_at) VALUES(?,?,?,?)",(username,hash_password(password),"admin",now())); c.commit(); audit(c,username,"admin.bootstrap","first admin created")
def create_user(c,actor,username,password,role="analyst"):
    if len(password)<12: raise ValueError("password must be at least 12 characters")
    c.execute("INSERT INTO users(username,password_hash,role,created_at) VALUES(?,?,?,?)",(username,hash_password(password),role,now())); c.commit(); audit(c,actor,"user.create",username)
def login(c,username,password,hours=12):
    r=c.execute("SELECT * FROM users WHERE username=?",(username,)).fetchone()
    if not r or not verify_password(password,r["password_hash"]): raise ValueError("invalid credentials")
    token=secrets.token_urlsafe(32); th=hashlib.sha256(token.encode()).hexdigest()
    exp=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(hours=hours)).isoformat()
    c.execute("INSERT INTO sessions VALUES(?,?,?)",(th,username,exp)); c.commit(); audit(c,username,"auth.login","session issued"); return token
def authenticate(c,token):
    if not token: return None
    th=hashlib.sha256(token.encode()).hexdigest()
    r=c.execute("SELECT * FROM sessions WHERE token_hash=?",(th,)).fetchone()
    if not r or r["expires_at"]<now(): return None
    return r["username"]
def reset_password(c,actor,username,new_password):
    if len(new_password)<12: raise ValueError("password must be at least 12 characters")
    cur=c.execute("UPDATE users SET password_hash=? WHERE username=?",(hash_password(new_password),username)); c.commit()
    if not cur.rowcount: raise ValueError("user not found")
    c.execute("DELETE FROM sessions WHERE username=?",(username,)); c.commit(); audit(c,actor,"user.password_reset",username)
