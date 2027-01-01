"""Bot & Credential Watch: advisory analysis of YOUR imported login logs. No blocking in v0.1."""
import csv, io, collections
def analyze_csv(text):
    rows=list(csv.DictReader(io.StringIO(text)))  # ts,ip,user,success
    by_ip=collections.defaultdict(lambda:{"users":set(),"fail":0,"ok":0})
    by_user_fail=collections.Counter()
    for r in rows:
        e=by_ip[r.get("ip","")]; e["users"].add(r.get("user",""))
        if str(r.get("success","")).lower() in ("1","true","yes"): e["ok"]+=1
        else: e["fail"]+=1; by_user_fail[r.get("user","")]+=1
    findings=[]
    for ip,e in by_ip.items():
        if len(e["users"])>=10 and e["fail"]>=20: findings.append({"type":"credential_stuffing_pattern","ip":ip,"users_tried":len(e["users"]),"failures":e["fail"],"severity":"high"})
        elif e["fail"]>=50: findings.append({"type":"failure_burst","ip":ip,"failures":e["fail"],"severity":"medium"})
    for user,n in by_user_fail.items():
        if n>=20: findings.append({"type":"account_targeted","user":user,"failures":n,"severity":"medium"})
    return {"events":len(rows),"findings":findings,"recommendations":["Rate-limit login attempts per IP and per account","Require MFA, prefer passkeys/authenticator over SMS","Alert on stuffing patterns; consider a WAF/bot challenge on login","Advisory only in v0.1: OmniWarden does not block traffic"]}
