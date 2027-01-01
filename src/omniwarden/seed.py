"""Fictional demo data, labeled DEMO everywhere it appears. No real people, companies or credentials."""
from .tools import verifyfirst, shadow_ai, vendor_baa, patch_watch
def seed(c):
    verifyfirst.set_codeword(c,"demo-owner","demo-code-word")
    verifyfirst.create_case(c,{"request_type":"wire","amount":18500,"channel":"voice_note","urgency":"high","new_payee":True,"changed_bank_details":True,"secrecy_requested":True,"known_sender":False,"callback_done":False,"codeword_ok":False,"note":"DEMO fictional case"},"demo-bookkeeper")
    shadow_ai.import_csv(c,"name,user,data_shared,personal_account\nChatGPT,demo-staff,client notes,yes\nClaude,demo-staff,,no\n",approved=("Claude",))
    vendor_baa.add_vendor(c,{"name":"DEMO AI Scribe Co","touches_phi":True,"baa_status":"pending","baa_expires":None,"trains_on_data":True,"note":"DEMO fictional vendor"})
    vendor_baa.add_vendor(c,{"name":"DEMO Approved Assistant","touches_phi":True,"baa_status":"signed","baa_expires":"2027-06-30","trains_on_data":False,"note":"DEMO fictional vendor"})
    patch_watch.record_findings(c,patch_watch.match_assets([{"name":"DEMO edge VPN","product":"ExampleVPN"}],[{"cve":"CVE-0000-DEMO","product":"ExampleVPN","due_date":"2020-01-01","known_ransomware":True}]))
    return {"seeded":True,"note":"All demo data is fictional and labeled DEMO."}
