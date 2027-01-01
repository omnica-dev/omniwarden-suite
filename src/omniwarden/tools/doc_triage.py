"""Fake Document Triage: flags for human review. NEVER certifies a document is real.
Do not store sensitive documents here; pass metadata/extracted fields only."""
from ..db import add_record
from ..approvals import request_approval
def analyze(meta):
    flags=[]
    if meta.get("created_after_issued"): flags.append("file created after claimed issue date")
    if meta.get("fonts_inconsistent"): flags.append("inconsistent fonts/rendering")
    if meta.get("name_mismatch"): flags.append("name differs across document and application")
    if meta.get("amount_mismatch"): flags.append("amounts do not reconcile")
    if meta.get("no_verifiable_issuer"): flags.append("issuer cannot be independently verified")
    if meta.get("edited_metadata"): flags.append("metadata shows post-creation editing")
    if meta.get("urgent_pressure"): flags.append("submitter applying urgency pressure")
    level="high" if len(flags)>=3 else "medium" if flags else "low"
    return {"flags":flags,"level":level,"verdict":"human_review_required" if flags else "no_flags_found_not_a_certification","note":"Flags only. Absence of flags does not prove authenticity."}
def queue_review(c,meta,requested_by):
    r=analyze(meta); rid=add_record(c,"doc_triage","review",{**meta,"result":r})
    aid=request_approval(c,"doc_triage",f"document review #{rid} ({r['level']})",requested_by) if r["flags"] else None
    return {"id":rid,"result":r,"approval_id":aid}
