"""Post / schedule Reels on the Facebook Page (same videos as Instagram) with the same Page token. Facebook can schedule natively, so no timer is needed.
   python tools/facebook_publish.py check              # token works? shows the Page name + whether the permission pages_manage_posts is present
   python tools/facebook_publish.py post 08            # publish one video now
   python tools/facebook_publish.py schedule           # schedule every video that has an ig_slot in the future (10 min .. 75 days ahead) and no fb_id yet
Needs the permission `pages_manage_posts` on the token (see docs/INSTAGRAM_SETUP.md, "Facebook Reels"). Videos are read from exports/short/ig_<name>.mp4 (the same files
as Instagram; locally they exist after the first Instagram post or `instagram_publish.prepare`). The result is saved as `fb_id` / `fb_scheduled` in config/status.v1.json.
Flow (Meta Reels Publishing API): 1) POST /{page}/video_reels upload_phase=start  2) upload the bytes to the returned upload_url  3) POST finish with
video_state=PUBLISHED or SCHEDULED (+ scheduled_publish_time)."""
import json, os, sys, time
from datetime import datetime
from pathlib import Path
import requests

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT / "tools"))
import instagram_publish as ig                                              # reuse config(), caption(), prepare(), status helpers
GRAPH = os.environ.get("FB_GRAPH_BASE", "https://graph.facebook.com")

def api(method, url, c, **kw):
    r = requests.request(method, url, headers={"Authorization": f"OAuth {c['access_token']}", **kw.pop("headers", {})}, timeout=600, **kw)
    try: body = r.json()
    except Exception: body = {"raw": r.text[:300]}
    if r.status_code >= 400 or "error" in body: raise RuntimeError(f"{method} {url.split('?')[0]} -> {r.status_code}: {json.dumps(body)[:400]}")
    return body

def page(c): return api("GET", f"{GRAPH}/{c['api_version']}/me", c, params={"fields": "id,name"})   # a Page token: /me is the Page

def reel(num, v, c, when=None):
    f = ig.prepare(v); size = f.stat().st_size; base = f"{GRAPH}/{c['api_version']}"; pg = page(c)["id"]
    start = api("POST", f"{base}/{pg}/video_reels", c, data={"upload_phase": "start"}); vid, up = start["video_id"], start["upload_url"]
    print(f"{num}: uploading {size / 1e6:.1f} MB to video {vid}...")
    with open(f, "rb") as fh: api("POST", up, c, headers={"offset": "0", "file_size": str(size)}, data=fh)
    data = {"upload_phase": "finish", "video_id": vid, "description": ig.caption(v)}
    if when: data.update(video_state="SCHEDULED", scheduled_publish_time=str(int(when.timestamp())))
    else: data["video_state"] = "PUBLISHED"
    api("POST", f"{base}/{pg}/video_reels", c, data=data)
    for _ in range(30):                                                        # wait until Facebook has processed the upload
        st = api("GET", f"{base}/{vid}", c, params={"fields": "status"}).get("status", {})
        print(f"{num}: {st.get('video_status')}");
        if st.get("video_status") in ("ready", "scheduled", "published"): break
        if st.get("video_status") == "error": raise RuntimeError(f"processing failed: {st}")
        time.sleep(10)
    return vid

def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"; c = ig.config(); d = ig.load()
    if cmd == "check":
        print("Page:", page(c))
        try: api("POST", f"{GRAPH}/{c['api_version']}/{page(c)['id']}/video_reels", c, data={"upload_phase": "start", "dry": "1"}); print("pages_manage_posts: looks OK")
        except RuntimeError as e: print("publishing check:", str(e)[:200])
        return
    todo = [sys.argv[2]] if cmd == "post" else [k for k, v in sorted(d.items()) if v.get("ig_slot") and not v.get("fb_id") and datetime.strptime(v["ig_slot"], "%Y-%m-%d %H:%M") > datetime.now()]
    for k in todo:
        if d[k].get("fb_id"): print(f"{k}: already on Facebook"); continue
        try:
            when = datetime.strptime(d[k]["ig_slot"], "%Y-%m-%d %H:%M") if cmd == "schedule" else None
            d[k]["fb_id"] = reel(k, d[k], c, when); d[k]["fb_scheduled"] = d[k]["ig_slot"] if when else ""; ig.save(d); print(f"{k}: done ({'scheduled ' + d[k]['ig_slot'] if when else 'published'})")
        except Exception as e: print(f"{k}: FAILED - {e}"); break
    if not todo: print("nothing to do")

if __name__ == "__main__": main()
