"""Offline check of ig_snapshot.py + analytics_store.py + the Instagram section of analytics_report.py (no network, no credentials, writes only to a temp folder):
   python tools/test_ig_snapshot.py"""
import json, subprocess, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import analytics_store as store, ig_snapshot as snap, instagram_publish as ig

ROOT = Path(__file__).resolve().parent.parent
status = json.loads((ROOT / "config" / "status.v1.json").read_text(encoding="utf-8"))
t = lambda n: status[n]["title"]
media = [  # newest first, as the API returns it; 03 appears twice (a deleted duplicate): the one we posted must win
    {"id": "m10", "caption": t("10") + "\n\nSpeeding...", "like_count": 5, "comments_count": 0, "permalink": "u10"},
    {"id": "m03b", "caption": t("03") + "\n\nx", "like_count": 1, "comments_count": 0, "permalink": "u03b"},
    {"id": "m03", "caption": t("03") + "\n\nx", "like_count": 6, "comments_count": 1, "permalink": "u03"},
    {"id": "m08", "caption": t("08") + "\n\nx", "like_count": 18, "comments_count": 2, "permalink": "u08"},
    {"id": "mX", "caption": "Some unrelated post\n\nx", "like_count": 99, "comments_count": 9, "permalink": "uX"},
]
status["03"]["ig_media_id"] = "m03"

def fake_api(insights):
    def api(method, url, c, **kw):
        if url.endswith("/media"): return {"data": media}
        if "/insights" in url:
            if not insights: raise RuntimeError("(#10) Application does not have permission for this action")
            metric = kw["params"]["metric"]
            if metric == "ig_reels_avg_watch_time": return {"data": [{"name": metric, "values": [{"value": 7300}]}]}
            return {"data": [{"name": k, "values": [{"value": v}]} for k, v in {"views": 900, "reach": 640, "saved": 4, "shares": 7, "total_interactions": 30}.items()]}
        return {"followers_count": 4, "follows_count": 0, "media_count": 9, "username": "x"}
    return api

fails = 0
def check(name, ok):
    global fails; print(("PASS" if ok else "FAIL"), name); fails += not ok

c = {"ig_user_id": "1", "access_token": "t", "api_version": "v1"}
ig.api = fake_api(False); acc, vids = snap.collect(c, status)
check("no permission: matched 3 videos, noise post ignored", sorted(vids) == ["03", "08", "10"])
check("no permission: likes/comments recorded, insights flagged off", vids["08"]["ig_likes"] == 18 and acc["insights_available"] is False and "ig_views" not in vids["08"])
check("duplicate post: the media id we posted wins", vids["03"]["ig_likes"] == 6)
ig.api = fake_api(True); acc2, vids2 = snap.collect(c, status)
check("with permission: views/reach/saves/shares/watch time", acc2["insights_available"] and vids2["08"]["ig_views"] == 900 and vids2["08"]["ig_shares"] == 7 and vids2["08"]["ig_avg_watch_s"] == 7.3)

tmp = Path(tempfile.mkdtemp()) / "log.json"
store.merge_today(channel={"subscribers": 27}, videos={"08": {"views": 1400, "avg_viewed_pct": 58.6}}, path=tmp, day="2026-10-26")
store.merge_today(instagram={"followers": 4}, videos={"08": {"ig_likes": 18}}, path=tmp, day="2026-10-26")                 # same day: must merge, not replace
store.merge_today(instagram=acc2, videos=vids2, path=tmp, day="2026-10-30")
log = store.load(tmp)
check("two tools, same day: both parts kept", log["snapshots"][0]["videos"]["08"] == {"views": 1400, "avg_viewed_pct": 58.6, "ig_likes": 18} and len(log["snapshots"]) == 2)
out = tmp.parent / "perf.md"
r = subprocess.run([sys.executable, str(ROOT / "tools" / "analytics_report.py"), "--log", str(tmp), "--out", str(out)], capture_output=True, text=True, encoding="utf-8")
md = out.read_text(encoding="utf-8") if out.exists() else ""
check("report builds with an Instagram section", r.returncode == 0 and "## Instagram" in md and "Followers:" in md)
check("report ranks Reels and compares formats", "| 08 |" in md and "Format on Instagram" in md and "Shares" in md)
sys.exit(1 if fails else 0)
