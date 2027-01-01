from .db import now, audit
def request_approval(c,tool,subject,requested_by):
    cur=c.execute("INSERT INTO approvals(tool,subject,requested_by,created_at) VALUES(?,?,?,?)",(tool,subject,requested_by,now())); c.commit()
    audit(c,requested_by,"approval.request",f"{tool}:{subject}"); return cur.lastrowid
def decide(c,approval_id,decided_by,approve,reason=""):
    r=c.execute("SELECT * FROM approvals WHERE id=?",(approval_id,)).fetchone()
    if not r: raise ValueError("approval not found")
    if r["status"]!="pending": raise ValueError("approval already decided")
    if r["requested_by"]==decided_by: raise ValueError("requester cannot approve their own request (separation of duties)")
    status="approved" if approve else "rejected"
    c.execute("UPDATE approvals SET status=?,decided_by=?,reason=?,decided_at=? WHERE id=?",(status,decided_by,reason,now(),approval_id)); c.commit()
    audit(c,decided_by,f"approval.{status}",f"#{approval_id} {reason}"); return status
def pending(c): return [dict(r) for r in c.execute("SELECT * FROM approvals WHERE status='pending' ORDER BY id")]
