"""Loopwarden AI-Speed Patch Watch. Matches YOUR asset list against a LOCAL feed file.
It never scans third parties. Feed format mirrors CISA KEV fields (cve, product, due_date, known_ransomware)."""
import json, datetime
from ..db import add_record
def load_feed(text): return json.loads(text)
def match_assets(assets,feed,today=None):
    today=today or datetime.date.today(); out=[]
    for a in assets:
        for v in feed:
            if v.get("product","").lower() in a.get("product","").lower() or a.get("product","").lower() in v.get("product","").lower():
                due=datetime.date.fromisoformat(v["due_date"]) if v.get("due_date") else None
                overdue=bool(due and due<today)
                urgency="critical" if overdue or v.get("known_ransomware") else "high" if due and (due-today).days<=7 else "medium"
                out.append({"asset":a.get("name"),"product":a.get("product"),"cve":v.get("cve"),"due_date":v.get("due_date"),"overdue":overdue,"urgency":urgency,"checklist":fix_checklist(a,v)})
    return sorted(out,key=lambda x:{"critical":0,"high":1,"medium":2}[x["urgency"]])
def fix_checklist(asset,vuln):
    return [f"Confirm {asset.get('name')} is in authorized scope and owned/managed by you","Snapshot/backup before change",f"Apply vendor fix for {vuln.get('cve')} or isolate the service","Human approver verifies the fix in a maintenance window","Re-check version and record evidence; close the finding only after verification"]
def record_findings(c,findings):
    return [add_record(c,"patch_watch","finding",f) for f in findings]
