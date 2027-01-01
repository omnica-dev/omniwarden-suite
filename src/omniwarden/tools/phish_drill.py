"""Phish Drill: AI Edition. AUTHORIZED TRAINING ONLY.
Lures are clearly labeled training content, contain no credential-harvesting links/forms,
and must only be sent to your own staff under a written training authorization."""
from ..db import add_record, list_records
TEMPLATES={
 "fake_ceo_wire":"[TRAINING SIMULATION] Hi, it is the owner. Urgent wire needed, keep it quiet. (Training: what should you do before acting?)",
 "fake_vendor_bank_change":"[TRAINING SIMULATION] Our bank details changed, please update before the next payment. (Training: how do you verify?)",
 "fake_it_reset":"[TRAINING SIMULATION] IT here, your MFA expires today, read me the code. (Training: what is the rule?)",
}
def create_campaign(c,name,template,audience_size,authorized_by):
    if template not in TEMPLATES: raise ValueError("unknown template")
    if not authorized_by: raise ValueError("written training authorization required (authorized_by)")
    cid=add_record(c,"phish_drill","campaign",{"name":name,"template":template,"lure":TEMPLATES[template],"audience_size":audience_size,"authorized_by":authorized_by,"simulated_sending":True})
    return {"id":cid,"simulated_sending":True,"note":"Sending is simulated in v0.1; no email is sent."}
def record_response(c,campaign_id,person,action):
    """action: reported | clicked_training_link | ignored | would_have_complied"""
    return add_record(c,"phish_drill","response",{"campaign_id":campaign_id,"person":person,"action":action})
def report(c,campaign_id):
    rs=[r["payload"] for r in list_records(c,"phish_drill","response") if r["payload"]["campaign_id"]==campaign_id]
    total=len(rs) or 1
    return {"responses":len(rs),"reported_rate":sum(r["action"]=="reported" for r in rs)/total,"risk_rate":sum(r["action"] in ("clicked_training_link","would_have_complied") for r in rs)/total,"recommendation":"Reward reporting, retrain on callback + code word, never shame staff."}
