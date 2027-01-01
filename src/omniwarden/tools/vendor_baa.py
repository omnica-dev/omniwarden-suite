"""Vendor & AI BAA Tracker+: which AI vendors touch PHI/client data, and is paperwork current?"""
import datetime
from ..db import add_record, list_records
def add_vendor(c,vendor):
    vid=add_record(c,"vendor_baa","vendor",vendor); return {"id":vid,**vendor}
def assess(vendor,today=None):
    today=today or datetime.date.today(); flags=[]
    exp=vendor.get("baa_expires")
    if vendor.get("touches_phi") and vendor.get("baa_status")!="signed": flags.append("PHI + no signed BAA: stop PHI use until resolved")
    if exp:
        d=(datetime.date.fromisoformat(exp)-today).days
        if d<0: flags.append("BAA expired")
        elif d<=60: flags.append(f"BAA renews in {d} days")
    if vendor.get("trains_on_data"): flags.append("Vendor may train on your data: verify opt-out in writing")
    if vendor.get("subprocessors_unknown"): flags.append("Subprocessors unknown: request current list")
    return {**vendor,"flags":flags,"red_flag":any("stop PHI" in f or "expired" in f for f in flags)}
def report(c,today=None):
    vs=[assess(r["payload"],today) for r in list_records(c,"vendor_baa","vendor")]
    return {"total":len(vs),"red_flags":[v for v in vs if v["red_flag"]],"renewals":[v for v in vs if any("renews" in f for f in v["flags"])],"vendors":vs}
