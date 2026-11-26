"""READ-ONLY Instagram analytics snapshot through the official Graph API, added to today's entry of config/analytics_log.json (see analytics_store.py).
   python tools/ig_snapshot.py
Records: followers, following, number of posts, and per Reel (matched to our video number by its caption): likes, comments and -- when the access token has the
`instagram_manage_insights` permission -- views, reach, saves, shares, total interactions and average watch time. Without that permission it still records likes and comments
and says so (see docs/INSTAGRAM_SETUP.md, 'two extra permissions'). It never posts or edits anything. Then run: python tools/analytics_report.py"""
import json, re, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT / "tools"))
import analytics_store as store
import instagram_publish as ig

def make_matcher(status):
    strip = lambda s: re.sub(r"[^\w ]+", "", s).strip().lower()
    by_title = {strip(v["title"]): k for k, v in status.items() if v.get("title")}
    by_media = {v["ig_media_id"]: k for k, v in status.items() if v.get("ig_media_id")}
    def match(media):
        if media["id"] in by_media: return by_media[media["id"]], True                 # exact: we posted this media id
        t = strip((media.get("caption") or "").split("\n")[0])
        return (by_title.get(t) or next((k for tt, k in by_title.items() if tt[:35] == t[:35]), None)), False
    return match

def collect(c=None, status=None):
    c = c or ig.config(); status = status or ig.load(); base = f"{ig.GRAPH}/{c['api_version']}"
    acc = ig.api("GET", f"{base}/{c['ig_user_id']}", c, params={"fields": "username,followers_count,follows_count,media_count"})
    page = ig.api("GET", f"{base}/{c['ig_user_id']}/media", c, params={"fields": "id,timestamp,like_count,comments_count,caption,media_product_type,permalink", "limit": 50})
    media = page["data"]
    while page.get("paging", {}).get("next"):                                      # 50 per page: without this the oldest posts drop out
        page = ig.api("GET", page["paging"]["next"], c); media += page["data"]
    match = make_matcher(status); videos = {}; insights_ok = None
    for m in media:
        n, exact = match(m)
        if not n: continue
        row = {"ig_likes": m.get("like_count", 0), "ig_comments": m.get("comments_count", 0), "ig_url": m.get("permalink")}
        if insights_ok is not False:
            got = None
            for metrics in ("views,reach,saved,shares,total_interactions", "plays,reach,saved,shares"):          # newer / older metric names
                try:
                    r = ig.api("GET", f"{base}/{m['id']}/insights", c, params={"metric": metrics}); got = {x["name"]: x["values"][0]["value"] for x in r["data"]}; break
                except Exception: continue
            if got is None: insights_ok = False                                                                    # permission missing: do not try the other Reels
            else:
                insights_ok = True
                row.update(ig_views=got.get("views", got.get("plays")), ig_reach=got.get("reach"), ig_saved=got.get("saved"), ig_shares=got.get("shares"), ig_interactions=got.get("total_interactions"))
                try:
                    w = ig.api("GET", f"{base}/{m['id']}/insights", c, params={"metric": "ig_reels_avg_watch_time"})["data"][0]["values"][0]["value"]; row["ig_avg_watch_s"] = round(w / 1000, 1)
                except Exception: pass
        if exact or n not in videos: videos[n] = row                                                               # the post we published wins; otherwise the newest post of that video
    account = {"followers": acc.get("followers_count"), "following": acc.get("follows_count"), "posts": acc.get("media_count"), "reels_matched": len(videos), "insights_available": bool(insights_ok)}
    return account, videos

def main():
    account, videos = collect()
    snap, k = store.merge_today(instagram=account, videos=videos)
    print(f"Instagram snapshot {snap['date']}: {account['followers']} followers, {account['posts']} posts, {account['reels_matched']} Reels matched to videos; "
          f"insights (views/reach/saves/shares): {'YES' if account['insights_available'] else 'NO - token lacks instagram_manage_insights, likes/comments only'}  -> analytics_log.json ({k} snapshots)")
    for n, v in sorted(videos.items(), key=lambda x: -((x[1].get("ig_views") or 0) + x[1]["ig_likes"] * 10))[:8]:
        print(f"  {n}: likes {v['ig_likes']}  comments {v['ig_comments']}" + (f"  views {v.get('ig_views')}  reach {v.get('ig_reach')}  saves {v.get('ig_saved')}  shares {v.get('ig_shares')}" if account["insights_available"] else ""))

if __name__ == "__main__": main()
