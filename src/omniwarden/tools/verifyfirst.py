"""VerifyFirst: verification workflow, NOT deepfake detection. Stops the wire/reset, proves the requester."""
import hashlib, hmac
from ..models import RiskResult
from ..db import add_record, add_evidence, now
from ..approvals import request_approval
def hash_codeword(word): return hashlib.sha256(("omniwarden:"+word.strip().lower()).encode()).hexdigest()
def set_codeword(c,owner,word):
    if len(word)<6: raise ValueError("code word too short")
    c.execute("INSERT INTO codewords(owner,codeword_hash,created_at) VALUES(?,?,?) ON CONFLICT(owner) DO UPDATE SET codeword_hash=excluded.codeword_hash",(owner,hash_codeword(word),now())); c.commit()
def check_codeword(c,owner,word):
    r=c.execute("SELECT codeword_hash FROM codewords WHERE owner=?",(owner,)).fetchone()
    return bool(r and hmac.compare_digest(r[0],hash_codeword(word)))
def risk_score(case):
    """case keys: amount, channel, urgency, new_payee, changed_bank_details, secrecy_requested, callback_done, codeword_ok, known_sender"""
    s=0; reasons=[]; actions=[]
    amt=float(case.get("amount",0) or 0)
    if amt>=10000: s+=30; reasons.append("large amount")
    elif amt>=1000: s+=15; reasons.append("material amount")
    if case.get("new_payee"): s+=20; reasons.append("new payee")
    if case.get("changed_bank_details"): s+=30; reasons.append("bank details changed")
    if case.get("urgency")=="high": s+=15; reasons.append("high urgency pressure")
    if case.get("secrecy_requested"): s+=20; reasons.append("secrecy requested")
    if case.get("channel") in ("voice_note","video_call","text","social"): s+=10; reasons.append(f"impersonation-prone channel: {case.get('channel')}")
    if not case.get("known_sender"): s+=10; reasons.append("sender not previously known")
    if case.get("callback_done"): s-=25
    else: actions.append("Call back on a previously known number (not one in the message)")
    if case.get("codeword_ok"): s-=20
    else: actions.append("Require the registered code word")
    s=max(0,min(100,s)); level="critical" if s>=70 else "high" if s>=45 else "medium" if s>=20 else "low"
    if level in ("high","critical"): actions.append("Hold payment/reset until a second approver signs off")
    return RiskResult(s,level,reasons,actions)
def create_case(c,case,requested_by):
    r=risk_score(case); cid=add_record(c,"verifyfirst","case",{**case,"risk":{"score":r.score,"level":r.level,"reasons":r.reasons}})
    add_evidence(c,"verifyfirst",f"case#{cid}",f"risk {r.level} {r.score}: {'; '.join(r.reasons)}")
    aid=request_approval(c,"verifyfirst",f"case#{cid} {case.get('request_type','request')} ${case.get('amount',0)}",requested_by) if r.level in ("high","critical","medium") else None
    return {"case_id":cid,"risk":r.__dict__,"approval_id":aid,"status":"held_for_approval" if aid else "proceed_with_standard_checks"}
