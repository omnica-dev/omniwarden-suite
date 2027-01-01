"""AI Incident Playbook Kit: generator + comms templates + evidence checklist."""
PLAYBOOKS={
 "deepfake_payment":{"title":"Deepfake / impersonation payment request","steps":["Freeze further payments to the payee","Preserve the message, headers, call logs and recordings","Call the real requester on a known number","Notify bank immediately about recall options","Reset any credentials shared during the incident","Brief staff with the verified facts only"]},
 "shadow_ai_leak":{"title":"Sensitive data pasted into public AI","steps":["Identify exactly what data and which tool/account","Request deletion from the vendor in writing","Assess notification duties with counsel (PHI/PII)","Rotate exposed secrets","Publish approved-tools list and retrain"]},
 "prompt_injection":{"title":"Bot manipulated by prompt injection","steps":["Disable the affected tool permissions","Preserve prompts, outputs and tool-call logs","Review what data/actions the bot touched","Add PromptShield rules and re-run the attack suite","Human-approve re-enabling consequential tools"]},
 "credential_attack":{"title":"Credential stuffing / account takeover attempt","steps":["Force password reset + MFA for targeted accounts","Review sessions and revoke unknown ones","Rate-limit and challenge login traffic","Check for mailbox rules / forwarding changes"]},
}
EVIDENCE=["Original message/file preserved unedited","Timestamps and time zone recorded","Who received it and what they did","Money/credential/data impact assessed","Bank/vendor/counsel notifications logged","Decisions and approvers recorded"]
def generate(kind,org="[Your Organization]"):
    if kind not in PLAYBOOKS: raise ValueError(f"unknown playbook; choose {sorted(PLAYBOOKS)}")
    p=PLAYBOOKS[kind]
    return {"kind":kind,"title":p["title"],"org":org,"steps":p["steps"],"evidence_checklist":EVIDENCE,
      "internal_comms":f"Team: we are handling a {p['title'].lower()} incident at {org}. Do not act on related requests until verified through VerifyFirst. Direct questions to [incident lead].",
      "external_comms":f"{org} is investigating a security incident and will share verified updates. We will never ask for passwords or MFA codes by phone or email."}
