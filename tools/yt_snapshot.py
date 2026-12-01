"""READ-ONLY performance snapshot: per-video numbers from YouTube Studio (views, comments, average % viewed) + Instagram likes/comments, appended to
config/analytics_log.json (one entry per day; running it twice in a day replaces that day's entry). Then run `python tools/analytics_report.py` to rebuild docs/PERFORMANCE.md.
   python tools/yt_snapshot.py
Uses the saved upload login (opens Chrome for about a minute; do not touch it). Never edits anything on YouTube/Instagram."""
import datetime, json, re, sys, time
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from chrome_driver import service as chrome_service

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT / "tools"))
CH = "UCBdYaXe_y7O38bzZJSzQxTA"; LOG = ROOT / "config" / "analytics_log.json"
status = json.loads((ROOT / "config" / "status.v1.json").read_text(encoding="utf-8"))
strip = lambda s: re.sub(r"[^\w ]+", "", s).strip().lower()                    # titles without emoji/punctuation
by_title = {strip(v["title"]): k for k, v in status.items() if v.get("yt_id")}
def num_for(title):
    t = strip(title)
    return by_title.get(t) or next((k for tt, k in by_title.items() if tt[:35] == t[:35]), None)

o = Options(); o.add_argument(f"--user-data-dir={ROOT / 'automation_profile'}"); o.add_argument("--profile-directory=AutomatedUpload")
for a in ("--no-sandbox", "--disable-dev-shm-usage", "--remote-debugging-port=9253", "--window-size=1500,1300"): o.add_argument(a)
o.add_experimental_option("excludeSwitches", ["enable-automation"]); o.add_experimental_option("useAutomationExtension", False)
d = webdriver.Chrome(service=chrome_service(), options=o)
def ints(s):
    s = (s or "").strip().replace(",", "")
    m = re.fullmatch(r"([\d.]+)([KM]?)", s)
    return round(float(m.group(1)) * {"": 1, "K": 1e3, "M": 1e6}[m.group(2)]) if m else None          # Studio writes 12K / 1.2M once numbers grow
vids = {}; channel = {}
try:
    # 1) Shorts list: duration | title | description | - | visibility | date | state | views | comments
    d.get(f"https://studio.youtube.com/channel/{CH}/videos/short"); time.sleep(9)
    if "Verify it" in d.execute_script("return document.body.innerText"): raise SystemExit("Google asks 'Verify it's you': sign in with this Chrome profile first; nothing recorded")
    for _ in range(6):
        lines = [l.strip() for l in d.execute_script("return document.body.innerText").split("\n")]
        for i, l in enumerate(lines):
            if re.fullmatch(r"\d+:\d{2}", l) and i + 1 < len(lines):
                n = num_for(lines[i + 1]); win = lines[i + 1:i + 14]
                if n and "Published" in win:
                    j = win.index("Published"); views, comments = ints(win[j + 1]), ints(win[j + 2])
                    vids.setdefault(n, {}).update(views=views, comments=comments or 0, duration=l)
        nxt = [e for e in d.find_elements(By.CSS_SELECTOR, "#navigate-after, ytcp-icon-button[aria-label='Next page']") if e.is_displayed() and e.get_attribute("aria-disabled") != "true"]
        if not nxt: break
        d.execute_script("arguments[0].click()", nxt[0]); time.sleep(3)
    # 2) analytics overview: channel totals + average % viewed of the top content (28 days)
    d.get(f"https://studio.youtube.com/channel/{CH}/analytics/tab-overview/period-default"); time.sleep(14)   # direct URL: the menu link is now called 'Insights'
    t = d.execute_script("return document.body.innerText")
    (ROOT / "logs").mkdir(exist_ok=True); (ROOT / "logs" / "snapshot_overview.txt").write_text(t, encoding="utf-8")      # raw page text, to diagnose a parse that comes back empty
    g = lambda pat: (re.search(pat, t, re.S).group(1) if re.search(pat, t, re.S) else None)
    channel = {"views_28d": ints(g(r"got\s+([\d.,]+[KM]?)\s+views") or g(r"\nViews\n([\d.,]+[KM]?)\n") or ""), "watch_hours_28d": g(r"Watch time \(hours\)\n([\d.,]+)"), "subscribers": ints(g(r"Realtime.*?\n(\d[\d,]*)\nSubscribers") or ""),
               "subs_change_28d": g(r"Subscribers\n([+\-]\d+)"), "views_48h": ints(g(r"([\d,]+)\nViews · Last 48 hours") or "")}
    for m in re.finditer(r"\n\d+\n(.+?)\n[A-Z][a-z]{2} \d+, \d{4}\n(?:Recent upload\n)?([\d:]+)\n\(([\d.]+)%\)\n([\d,]+)", t):
        n = num_for(m.group(1))
        if n: vids.setdefault(n, {}).update(avg_view_duration=m.group(2), avg_viewed_pct=float(m.group(3)), views_28d=ints(m.group(4)))
finally:
    d.quit()

ig = {}
try:                                                                              # Instagram likes/comments through the official API (optional)
    import instagram_publish as igp
    c = igp.config(); base = f"{igp.GRAPH}/{c['api_version']}"
    ig["followers"] = igp.api("GET", f"{base}/{c['ig_user_id']}", c, params={"fields": "followers_count"}).get("followers_count")
    posts = igp.api("GET", f"{base}/{c['ig_user_id']}/media", c, params={"fields": "like_count,comments_count,caption,timestamp", "limit": 50})["data"]
    for p in posts:
        n = num_for((p.get("caption") or "").split("\n")[0])
        if n: vids.setdefault(n, {}).update(ig_likes=p.get("like_count", 0), ig_comments=p.get("comments_count", 0))
except BaseException as e: print("Instagram part skipped:", str(e)[:100])

import analytics_store as store                                              # add to today's entry (keeps the Instagram part if ig_snapshot.py ran first)
snap, k = store.merge_today(channel=channel, instagram=ig, videos=vids)
today = snap["date"]
print(f"snapshot {today}: {len(vids)} videos, channel {channel}, IG followers {ig.get('followers')} -> {LOG.name} ({k} snapshots)")
for n, v in sorted(vids.items(), key=lambda x: -(x[1].get("views") or 0))[:8]: print(f"  {n} views {v.get('views')}  avg viewed {v.get('avg_viewed_pct', '-')}%  comments {v.get('comments')}  IG likes {v.get('ig_likes', '-')}")
