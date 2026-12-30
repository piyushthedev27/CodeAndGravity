"""Publish the rendered videos to Instagram Reels through Meta's official API (Facebook Login path = local-file upload, no public URL).
   python tools/instagram_publish.py check            # token + account OK?
   python tools/instagram_publish.py plan             # what would be posted, and when
   python tools/instagram_publish.py post 08          # post one video now
   python tools/instagram_publish.py stats            # followers + likes/comments per Reel (plays/reach need the instagram_manage_insights permission)
   python tools/instagram_publish.py next             # print the ig_*.mp4 file name of the next due video (used by the GitHub workflow)
   python tools/instagram_publish.py due              # post every video whose ig_slot has passed (run this every ~15 min, e.g. Windows Task Scheduler)
Setup + credentials: see docs/INSTAGRAM_SETUP.md. Credentials live in config/instagram.json (gitignored) or env vars IG_USER_ID / IG_ACCESS_TOKEN.
Flow per video (documented by Meta): 1) POST /{ig-user-id}/media  media_type=REELS & upload_type=resumable -> container id
  2) POST rupload.facebook.com/ig-api-upload/{ver}/{container}  (raw bytes, headers offset + file_size)
  3) poll the container until status_code == FINISHED   4) POST /{ig-user-id}/media_publish  creation_id=container."""
import json, os, subprocess, sys, time
from datetime import datetime
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent.parent
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
STATUS = Path(os.environ.get("IG_STATUS_FILE", ROOT / "config" / "status.v1.json"))
GRAPH = os.environ.get("IG_GRAPH_BASE", "https://graph.facebook.com")          # overridable so the tool can be tested against a mock
RUPLOAD = os.environ.get("IG_RUPLOAD_BASE", "https://rupload.facebook.com")
IG_TAGS = ["satisfying", "simulation", "ballphysics", "oddlysatisfying"]            # 4 fixed + the video's own format tag = 5 (Instagram says hashtags do not add reach; more than 5 only looks spammy)

def config():
    p = ROOT / "config" / "instagram.json"
    c = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    c["ig_user_id"] = os.environ.get("IG_USER_ID", c.get("ig_user_id", ""))
    c["access_token"] = os.environ.get("IG_ACCESS_TOKEN", c.get("access_token", ""))
    c.setdefault("api_version", "v26.0")
    if not c["ig_user_id"] or not c["access_token"]:
        raise SystemExit("Missing credentials. Fill config/instagram.json (see docs/INSTAGRAM_SETUP.md).")
    return c

def load(): return json.loads(STATUS.read_text(encoding="utf-8"))
def save(d): STATUS.write_text(json.dumps(d, indent=4, ensure_ascii=False), encoding="utf-8")

def caption(v):
    """Instagram caption: hook title, first description sentence, a line that asks for a send (shares by message are a top Reels signal), then 5 hashtags (IG shows ~125 chars before 'more')."""
    first = v["description"].split("\n")[0]
    own = [w for w in v["description"].split() if w.startswith("#") and w[1:] not in ("shorts", "viral", "reels") + tuple(IG_TAGS)]
    tags = (["#" + t for t in IG_TAGS] + own[:1])[:5]
    full = "Full video on YouTube: Code and Gravity (link in bio)\n\n" if "Full " in v["description"] and "youtu.be" in v["description"] else ""
    return f'{v["title"]}\n\n{first}\n\n{full}Send this to someone who would watch it twice. New loop every day: follow @codeandgravity\n\n' + " ".join(tags)

def prepare(v):
    """Re-encode to what Instagram wants (constant ~4 Mb/s: the crf 20 file of video 40 was rejected by Instagram with ProcessingFailedError every time, the same clip at constant 4 Mb/s was accepted; exact trigger unknown): H.264 + AAC, yuv420p limited range, 30 fps, faststart. Returns the file path."""
    import imageio_ffmpeg
    src, dst = ROOT / v["export_path"], ROOT / Path(v["export_path"]).parent / ("ig_" + Path(v["export_path"]).name)
    if dst.exists() and not src.exists(): return dst                        # cloud run: only the ready-made ig_ file is downloaded
    if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-i", str(src), "-vf", "scale=in_range=pc:out_range=tv,format=yuv420p",
                        "-r", "30", "-c:v", "libx264", "-profile:v", "high", "-b:v", "4000k", "-maxrate", "4000k", "-bufsize", "8000k", "-x264-params", "nal-hrd=cbr:force-cbr=1", "-c:a", "aac", "-b:a", "128k", "-ar", "44100",
                        "-movflags", "+faststart", str(dst)], check=True)
    return dst

def api(method, url, c, **kw):
    r = requests.request(method, url, headers={"Authorization": f"OAuth {c['access_token']}", **kw.pop("headers", {})}, timeout=300, **kw)
    try: body = r.json()
    except Exception: body = {"raw": r.text[:300]}
    if r.status_code >= 400 or "error" in body:
        raise RuntimeError(f"{method} {url.split('?')[0]} -> {r.status_code}: {json.dumps(body)[:400]}")
    return body

def publish(num, v, c):
    f = prepare(v); size = f.stat().st_size; base = f"{GRAPH}/{c['api_version']}"
    print(f"{num}: creating container ({size / 1e6:.1f} MB)...")
    box = api("POST", f"{base}/{c['ig_user_id']}/media", c, data={"media_type": "REELS", "upload_type": "resumable", "caption": caption(v)})
    cid = box["id"]
    print(f"{num}: uploading file to container {cid}...")
    with open(f, "rb") as fh:
        api("POST", f"{RUPLOAD}/ig-api-upload/{c['api_version']}/{cid}", c, headers={"offset": "0", "file_size": str(size)}, data=fh)
    for i in range(30):                                                       # Meta suggests ~1/min for <=5 min; videos this small finish fast
        s = api("GET", f"{base}/{cid}", c, params={"fields": "status_code,status"})
        print(f"{num}: container status {s.get('status_code')}")
        if s.get("status_code") == "FINISHED": break
        if s.get("status_code") in ("ERROR", "EXPIRED"): raise RuntimeError(f"container {s}")
        time.sleep(float(os.environ.get("IG_POLL_SECONDS", 10)))
    else: raise RuntimeError("container never reached FINISHED")
    out = api("POST", f"{base}/{c['ig_user_id']}/media_publish", c, data={"creation_id": cid})
    print(f"{num}: PUBLISHED media id {out['id']}")
    return out["id"]

def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "plan"; d = load()
    if cmd == "plan":
        for k, v in sorted(d.items()):
            print(k, "POSTED" if v.get("ig_media_id") else ("due " + v.get("ig_slot", "not set")), "|", v["title"].encode("ascii", "replace").decode()[:58])
        return
    def due_list():                                                           # slot passed, not posted yet; max ONE per run (never dumps a backlog)
        return [k for k, v in sorted(d.items(), key=lambda kv: (kv[1].get("ig_slot") or "", int(kv[0]))) if v.get("ig_slot") and not v.get("ig_media_id")
                and datetime.strptime(v["ig_slot"], "%Y-%m-%d %H:%M") <= datetime.now()][:1]   # oldest slot first (was: by number as text, so "100" came before "89")
    if cmd == "next":
        for k in due_list(): print("ig_" + Path(d[k]["export_path"]).name)
        return
    c = config()
    if cmd == "stats":
        base = f"{GRAPH}/{c['api_version']}"
        print("account:", api("GET", f"{base}/{c['ig_user_id']}", c, params={"fields": "username,followers_count,follows_count,media_count"}))
        for m in api("GET", f"{base}/{c['ig_user_id']}/media", c, params={"fields": "timestamp,like_count,comments_count,caption", "limit": 50})["data"]:
            line = f"{m['timestamp'][:16]}  likes {m.get('like_count', 0):>3}  comments {m.get('comments_count', 0):>2}  {(m.get('caption') or '')[:45]!r}"
            try:
                ins = api("GET", f"{base}/{m['id']}/insights", c, params={"metric": "plays,reach,saved,shares"})
                line += "  " + str({x["name"]: x["values"][0]["value"] for x in ins["data"]})
            except Exception: pass                                                # no insights permission: likes/comments only
            print(line)
        return
    if cmd == "check":
        r = api("GET", f"{GRAPH}/{c['api_version']}/{c['ig_user_id']}", c, params={"fields": "username,media_count"})
        print("OK, Instagram account:", r); return
    todo = [sys.argv[2]] if cmd == "post" else due_list()
    failed = False
    for k in todo:
        if d[k].get("ig_media_id"): print(f"{k}: already posted"); continue
        try:
            d[k]["ig_media_id"] = publish(k, d[k], c); d[k]["ig_posted_at"] = datetime.now().strftime("%Y-%m-%d %H:%M"); save(d)
        except Exception as e:
            print(f"{k}: FAILED - {e}"); failed = True
    if not todo: print("nothing due")
    if failed: sys.exit(1)                                                    # so GitHub Actions / Task Scheduler show the run as failed

if __name__ == "__main__": main()
