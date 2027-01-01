"""Help-Desk Reset Guard: vishing-resistant identity proofing. Manager approval, callback, no secrets by phone."""
from ..db import add_record
from ..approvals import request_approval
CHECKS=["callback_on_file_number","manager_confirmed","employee_id_verified","recent_activity_confirmed","no_urgency_pressure","requester_not_asking_for_mfa_bypass"]
def score(checks):
    done=[k for k in CHECKS if checks.get(k)]; missing=[k for k in CHECKS if not checks.get(k)]
    return {"passed":len(done),"total":len(CHECKS),"missing":missing,"ready":len(missing)==0}
def create_case(c,case,requested_by):
    s=score(case.get("checks",{})); rid=add_record(c,"reset_guard","case",{**case,"score":s})
    aid=request_approval(c,"reset_guard",f"reset for {case.get('account','account')} case#{rid}",requested_by)
    return {"id":rid,"score":s,"approval_id":aid,"status":"held_for_manager_approval","rule":"Never reset on voice familiarity alone; AI can clone a voice from seconds of audio."}
