"""Runs tools/instagram_setup.py against a pretend Meta server: checks the 3 calls and the config it writes."""
import json, os, subprocess, sys, tempfile, threading, shutil
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs
ROOT = Path(__file__).resolve().parent.parent; seen = []
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        u = urlparse(self.path); q = {k: v[0] for k, v in parse_qs(u.query).items()}; seen.append((u.path, q))
        if u.path.endswith("/oauth/access_token"): out = {"access_token": "LONGUSER"}
        elif u.path.endswith("/me/accounts"): out = {"data": [{"id": "P1", "name": "My Page", "access_token": "PAGETOKEN"}]}
        else: out = {"instagram_business_account": {"id": "17841400000", "username": "code_and_gravity"}}
        b = json.dumps(out).encode(); self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(b)
srv = HTTPServer(("127.0.0.1", 8793), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
cfg, setup = ROOT / "config" / "instagram.json", ROOT / "config" / "instagram_setup.json"
bak = {p: p.read_bytes() for p in (cfg, setup) if p.exists()}
try:
    setup.write_text(json.dumps({"app_id": "A1", "app_secret": "S1", "short_token": "SHORT"}))
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "instagram_setup.py")], env=dict(os.environ, IG_GRAPH_BASE="http://127.0.0.1:8793", PYTHONIOENCODING="utf-8"), capture_output=True, text=True, encoding="utf-8")
    print(r.stdout, r.stderr[-300:]); out = json.loads(cfg.read_text())
    ex = seen[0][1]
    checks = {"exchange sends client_id/secret/fb_exchange_token": ex.get("client_id") == "A1" and ex.get("client_secret") == "S1" and ex.get("fb_exchange_token") == "SHORT" and ex.get("grant_type") == "fb_exchange_token",
              "me/accounts uses the long-lived user token": seen[1][1].get("access_token") == "LONGUSER",
              "ig lookup uses the Page token": seen[2][1].get("access_token") == "PAGETOKEN",
              "config has ig id + page token": out["ig_user_id"] == "17841400000" and out["access_token"] == "PAGETOKEN"}
    for k, ok in checks.items(): print("PASS" if ok else "FAIL", k)
    ok_all = all(checks.values())
finally:
    for p in (cfg, setup): p.unlink(missing_ok=True)
    for p, b in bak.items(): p.write_bytes(b)
sys.exit(0 if ok_all else 1)
