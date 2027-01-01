import sqlite3, json, datetime
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
SCHEMA="""
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL, role TEXT NOT NULL DEFAULT 'admin', created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS sessions(token_hash TEXT PRIMARY KEY, username TEXT NOT NULL, expires_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS audit_log(id INTEGER PRIMARY KEY, ts TEXT NOT NULL, actor TEXT NOT NULL, action TEXT NOT NULL, detail TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS approvals(id INTEGER PRIMARY KEY, tool TEXT NOT NULL, subject TEXT NOT NULL, requested_by TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending', decided_by TEXT, reason TEXT, created_at TEXT NOT NULL, decided_at TEXT);
CREATE TABLE IF NOT EXISTS evidence(id INTEGER PRIMARY KEY, tool TEXT NOT NULL, subject TEXT NOT NULL, detail TEXT NOT NULL, created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS codewords(id INTEGER PRIMARY KEY, owner TEXT UNIQUE NOT NULL, codeword_hash TEXT NOT NULL, created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS records(id INTEGER PRIMARY KEY, tool TEXT NOT NULL, kind TEXT NOT NULL, payload TEXT NOT NULL, created_at TEXT NOT NULL);
"""
def connect(path="omniwarden.db"):
    c=sqlite3.connect(path); c.row_factory=sqlite3.Row; c.executescript(SCHEMA); return c
def audit(c,actor,action,detail):
    c.execute("INSERT INTO audit_log(ts,actor,action,detail) VALUES(?,?,?,?)",(now(),actor,action,detail)); c.commit()
def add_record(c,tool,kind,payload):
    cur=c.execute("INSERT INTO records(tool,kind,payload,created_at) VALUES(?,?,?,?)",(tool,kind,json.dumps(payload),now())); c.commit(); return cur.lastrowid
def list_records(c,tool=None,kind=None):
    q="SELECT * FROM records WHERE 1=1"; a=[]
    if tool: q+=" AND tool=?"; a.append(tool)
    if kind: q+=" AND kind=?"; a.append(kind)
    return [{**dict(r),"payload":json.loads(r["payload"])} for r in c.execute(q+" ORDER BY id",a)]
def add_evidence(c,tool,subject,detail):
    cur=c.execute("INSERT INTO evidence(tool,subject,detail,created_at) VALUES(?,?,?,?)",(tool,subject,detail,now())); c.commit(); return cur.lastrowid
