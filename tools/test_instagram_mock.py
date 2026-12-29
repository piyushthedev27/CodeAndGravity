"""Run the full Instagram publish flow against a local PRETEND Meta server and check every request is what Meta's docs require.
(This proves our logic + request shapes. It does not prove your real token works - use `instagram_publish.py check` for that.)"""
import json, os, shutil, subprocess, sys, tempfile, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
seen, TOKEN = [], "TESTTOKEN"
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _send(self, obj, code=200): b = json.dumps(obj).encode(); self.send_response(code); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        seen.append(("GET", self.path, self.headers.get("Authorization")))
        self._send({"id": "C1", "status_code": "FINISHED"} if "/C1" in self.path else {"username": "mock_account", "id": "U1", "media_count": 3})
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0)); body = self.rfile.read(n)
        seen.append(("POST", self.path, self.headers.get("Authorization"), dict(self.headers), body if n < 2000 else len(body)))
        if "/ig-api-upload/" in self.path: self._send({"success": True, "message": "Upload successful."})
        elif self.path.endswith("/media_publish"): self._send({"id": "M99"})
        else: self._send({"id": "C1", "uri": "x"})
srv = HTTPServer(("127.0.0.1", 8794), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
tmp = Path(tempfile.mkdtemp()); shutil.copy(ROOT / "config" / "status.v1.json", tmp / "status.json")
env = dict(os.environ, IG_GRAPH_BASE="http://127.0.0.1:8794", IG_RUPLOAD_BASE="http://127.0.0.1:8794", IG_USER_ID="U1", IG_ACCESS_TOKEN=TOKEN, IG_STATUS_FILE=str(tmp / "status.json"), IG_POLL_SECONDS="0", PYTHONIOENCODING="utf-8")
r = subprocess.run([sys.executable, str(ROOT / "tools" / "instagram_publish.py"), "post", "07"], env=env, capture_output=True, text=True, encoding="utf-8")
print(r.stdout, r.stderr[-400:])
P = [x for x in seen if x[0] == "POST"]
create, up, pub = P[0], P[1], P[2]
size = (ROOT / "exports" / "short" / "ig_v1_07_name_happy_birthday.mp4").stat().st_size
checks = {
 "container POST to /v26.0/U1/media": create[1].endswith("/v26.0/U1/media"),
 "container has media_type=REELS + upload_type=resumable + caption": all(k in create[4].decode() for k in ("media_type=REELS", "upload_type=resumable", "caption=")),
 "Authorization: OAuth <token> on every call": all(x[2] == f"OAuth {TOKEN}" for x in seen),
 "rupload path /ig-api-upload/v26.0/C1": up[1] == "/ig-api-upload/v26.0/C1",
 "rupload headers offset=0 and file_size matches": up[3].get("offset") == "0" and up[3].get("file_size") == str(size),
 "rupload body is the whole file": up[4] == size,
 "status polled before publish": any(x[0] == "GET" and "status_code" in x[1] for x in seen),
 "media_publish with creation_id=C1": pub[1].endswith("/v26.0/U1/media_publish") and b"creation_id=C1" in pub[4],
 "media id saved to status": json.loads((tmp / "status.json").read_text(encoding="utf-8"))["07"].get("ig_media_id") == "M99",
}
for k, ok in checks.items(): print("PASS" if ok else "FAIL", k)
sys.exit(0 if all(checks.values()) else 1)
