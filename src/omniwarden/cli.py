import argparse, json, sys, getpass
from .config import Config
from .db import connect
from . import auth, seed as seed_mod
from .approvals import pending, decide
from .tools import promptshield, verifyfirst, shadow_ai, patch_watch, bot_watch, playbook, vendor_baa
def main(argv=None):
    p=argparse.ArgumentParser(prog="omniwarden",description="Omnica AI-defense suite (defensive, authorized-only)")
    p.add_argument("--db",default=Config().db_path)
    sub=p.add_subparsers(dest="cmd",required=True)
    sub.add_parser("init-db"); sub.add_parser("seed"); sub.add_parser("health"); sub.add_parser("approvals"); sub.add_parser("vendor-report"); sub.add_parser("shadow-report"); sub.add_parser("attack-suite")
    s=sub.add_parser("serve"); s.add_argument("--host",default=Config().host); s.add_argument("--port",type=int,default=Config().port)
    s=sub.add_parser("bootstrap-admin"); s.add_argument("username")
    s=sub.add_parser("login"); s.add_argument("username")
    s=sub.add_parser("reset-password"); s.add_argument("username")
    s=sub.add_parser("approve"); s.add_argument("id",type=int); s.add_argument("--by",required=True); s.add_argument("--reject",action="store_true")
    s=sub.add_parser("promptshield-scan"); s.add_argument("text")
    s=sub.add_parser("verify-risk"); s.add_argument("json_case")
    s=sub.add_parser("shadow-import"); s.add_argument("csv_file")
    s=sub.add_parser("patch-check"); s.add_argument("assets_json"); s.add_argument("feed_json")
    s=sub.add_parser("bot-analyze"); s.add_argument("csv_file")
    s=sub.add_parser("playbook"); s.add_argument("kind")
    a=p.parse_args(argv); c=connect(a.db)
    out=None
    if a.cmd=="init-db": out={"db":a.db,"status":"initialized"}
    elif a.cmd=="seed": out=seed_mod.seed(c)
    elif a.cmd=="health": out={"status":"ok"}
    elif a.cmd=="serve":
        from .web import serve; cfg=Config(db_path=a.db,host=a.host,port=a.port,require_auth=Config().require_auth); serve(cfg); return 0
    elif a.cmd=="bootstrap-admin": auth.bootstrap_admin(c,a.username,getpass.getpass("Admin password (12+ chars): ")); out={"admin":a.username}
    elif a.cmd=="login": out={"token":auth.login(c,a.username,getpass.getpass("Password: "))}
    elif a.cmd=="reset-password": auth.reset_password(c,"operator-cli",a.username,getpass.getpass("New password: ")); out={"reset":a.username}
    elif a.cmd=="approvals": out=pending(c)
    elif a.cmd=="approve": out={"status":decide(c,a.id,a.by,not a.reject)}
    elif a.cmd=="promptshield-scan": out=promptshield.scan_input(a.text)
    elif a.cmd=="verify-risk": out=verifyfirst.risk_score(json.loads(a.json_case)).__dict__
    elif a.cmd=="shadow-import": out=shadow_ai.import_csv(c,open(a.csv_file).read())
    elif a.cmd=="shadow-report": out=shadow_ai.report(c)
    elif a.cmd=="vendor-report": out=vendor_baa.report(c)
    elif a.cmd=="patch-check": out=patch_watch.match_assets(json.load(open(a.assets_json)),json.load(open(a.feed_json)))
    elif a.cmd=="bot-analyze": out=bot_watch.analyze_csv(open(a.csv_file).read())
    elif a.cmd=="playbook": out=playbook.generate(a.kind)
    elif a.cmd=="attack-suite": out=promptshield.run_attack_suite()
    print(json.dumps(out,indent=2,default=str)); return 0
if __name__=="__main__": sys.exit(main())
