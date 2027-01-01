"""Local web hub (stdlib http.server). Loopback by default.
Set OMNIWARDEN_REQUIRE_AUTH=1 and create an admin before exposing beyond loopback, behind TLS."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from . import TOOLS, __version__
from .db import connect
from .auth import authenticate
from .tools import promptshield, verifyfirst, bot_watch, playbook
CSS="body{font-family:system-ui;background:#FFF8EC;color:#0E4D2E;margin:2rem}h1{color:#0E4D2E}.card{background:#fff;border:2px solid #E39A2D;border-radius:12px;padding:1rem;margin:.6rem 0}.price{color:#8a5a00;font-weight:600}"
def hub_html():
    cards="".join(f'<div class="card"><h2>{n}</h2><p>{d}</p><p class="price">{p}</p></div>' for _,n,d,p in TOOLS)
    return f"<!doctype html><title>OmniWarden Suite</title><style>{CSS}</style><h1>◉ OmniWarden Suite</h1><p>Omnica AI-defense — OmniSafe × OmniAI. Defensive, authorized-only, human-verified. Working name; trademark/domain pending. Demo data is fictional and labeled. Simulated sending is labeled.</p>{cards}"
def make_handler(cfg):
    class H(BaseHTTPRequestHandler):
        def log_message(self,*a): pass
        def _send(self,code,body,ctype="application/json"):
            b=body.encode() if isinstance(body,str) else json.dumps(body).encode()
            self.send_response(code); self.send_header("Content-Type",ctype); self.send_header("Content-Length",str(len(b))); self.end_headers(); self.wfile.write(b)
        def _auth_ok(self):
            if not cfg.require_auth: return True
            token=(self.headers.get("Authorization") or "").removeprefix("Bearer ").strip()
            return authenticate(connect(cfg.db_path),token) is not None
        def do_GET(self):
            if self.path=="/health": return self._send(200,{"status":"ok","version":__version__,"tools":len(TOOLS)})
            if self.path=="/": return self._send(200,hub_html(),"text/html; charset=utf-8")
            if self.path=="/api/tools": return self._send(200,[{"id":i,"name":n,"description":d,"pricing":p} for i,n,d,p in TOOLS])
            return self._send(404,{"error":"not found"})
        def do_POST(self):
            if not self._auth_ok(): return self._send(401,{"error":"unauthorized"})
            try: data=json.loads(self.rfile.read(int(self.headers.get("Content-Length",0))) or b"{}")
            except Exception: return self._send(400,{"error":"invalid json"})
            routes={"/api/promptshield/scan":lambda:promptshield.scan_input(data.get("text","")),
                    "/api/verifyfirst/risk":lambda:verifyfirst.risk_score(data).__dict__,
                    "/api/bot-watch/analyze":lambda:bot_watch.analyze_csv(data.get("csv","")),
                    "/api/playbook":lambda:playbook.generate(data.get("kind","deepfake_payment"),data.get("org","[Your Organization]"))}
            if self.path in routes:
                try: return self._send(200,routes[self.path]())
                except Exception as e: return self._send(400,{"error":str(e)})
            return self._send(404,{"error":"not found"})
    return H
def serve(cfg):
    print(f"OmniWarden hub on http://{cfg.host}:{cfg.port} (loopback default)")
    ThreadingHTTPServer((cfg.host,cfg.port),make_handler(cfg)).serve_forever()
