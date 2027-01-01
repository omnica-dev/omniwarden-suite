"""Shadow AI Inventory: survey + CSV/DNS-log-style import. No endpoint agent in v0.1."""
import csv, io, collections
from ..db import add_record, list_records
KNOWN_AI={"chatgpt.com":"ChatGPT","claude.ai":"Claude","gemini.google.com":"Gemini","copilot.microsoft.com":"Copilot","perplexity.ai":"Perplexity","character.ai":"Character.AI","poe.com":"Poe","huggingface.co":"Hugging Face"}
def classify(tool,approved):
    name=tool.get("name",""); data=(tool.get("data_shared") or "").lower()
    if name in approved: base="approved"
    elif tool.get("personal_account"): base="unapproved_personal"
    else: base="unapproved"
    risk="low"
    if any(k in data for k in ("patient","phi","client","customer","financial","password","secret")): risk="high"
    elif data: risk="medium"
    if base=="approved" and risk=="high": risk="medium"
    return {**tool,"status":base,"risk":risk}
def import_csv(c,text,approved=()):
    rows=list(csv.DictReader(io.StringIO(text))); out=[]
    for row in rows:
        t=classify({"name":row.get("name") or row.get("tool",""),"user":row.get("user",""),"data_shared":row.get("data_shared",""),"personal_account":str(row.get("personal_account","")).lower() in ("1","true","yes")},set(approved))
        t["id"]=add_record(c,"shadow_ai","tool",t); out.append(t)
    return out
def import_dns_log(c,text,approved=()):
    """Lines: timestamp user domain  (space/comma separated). Only known AI domains are recorded."""
    out=[]
    for line in text.splitlines():
        parts=line.replace(","," ").split()
        if len(parts)<3: continue
        user,domain=parts[1],parts[2].lower().removeprefix("www.")
        if domain in KNOWN_AI:
            t=classify({"name":KNOWN_AI[domain],"user":user,"data_shared":"","personal_account":False},set(approved))
            t["id"]=add_record(c,"shadow_ai","tool",t); out.append(t)
    return out
def report(c):
    tools=[r["payload"] for r in list_records(c,"shadow_ai","tool")]
    return {"total":len(tools),"by_risk":dict(collections.Counter(t["risk"] for t in tools)),"by_status":dict(collections.Counter(t["status"] for t in tools)),"high_risk":[t for t in tools if t["risk"]=="high"],"recommendation":"Publish an approved-tools list, give staff a sanctioned alternative, and train on never pasting patient/client/financial data into public AI."}
