"""Build docs/PERFORMANCE.md from config/analytics_log.json (made by tools/yt_snapshot.py): which videos and which FORMATS perform, and what that means for the content plan.
   python tools/analytics_report.py                      # writes docs/PERFORMANCE.md
   python tools/analytics_report.py --log other.json --out other.md     # (for tests)
Everything above the notes marker is regenerated every time; what you or Claude write between <!-- NOTES START --> and <!-- NOTES END --> is kept.
Fair comparison: only videos at least MIN_AGE days old are ranked (a Short's views arrive in the first days); a format needs MIN_VIDEOS such videos before it gets a verdict.
Verdict rule (from docs/FORMATS.md): >= channel median -> CONTINUE, between half and the median -> WATCH, below half -> DROP-CANDIDATE."""
import datetime, json, re, statistics, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
a = sys.argv[1:]; LOG = Path(a[a.index("--log") + 1]) if "--log" in a else ROOT / "config" / "analytics_log.json"
OUT = Path(a[a.index("--out") + 1]) if "--out" in a else ROOT / "docs/PERFORMANCE.md"
MIN_AGE, MIN_VIDEOS = 3, 3
NS, NE = "<!-- NOTES START -->", "<!-- NOTES END -->"
status = json.loads((ROOT / "config" / "status.v1.json").read_text(encoding="utf-8"))
log = json.loads(LOG.read_text(encoding="utf-8")); snaps = log["snapshots"]
if not snaps: raise SystemExit("no snapshots yet: run python tools/yt_snapshot.py first")
cur = snaps[-1]
yt = next((s for s in reversed(snaps) if any(v.get("views") is not None for v in s["videos"].values())), cur)
if yt is not cur:   # Instagram-only snapshot today: YouTube numbers come from the newest snapshot that has them, Instagram fields from today's
    cur = {**cur, "channel": yt.get("channel", {}), "videos": {n: {**v, **{k: x for k, x in cur["videos"].get(n, {}).items() if k.startswith("ig_")}} for n, v in yt["videos"].items()}}
prev = snaps[-2] if len(snaps) > 1 else None; today = datetime.date.fromisoformat(cur["date"])

def fmt_of(num):
    f = ROOT / "specs" / f"{status[num]['spec']}.json"; s = json.loads(f.read_text(encoding="utf-8")); p = s.get("params", {}); ph = s["physics"]
    if ph == "rings": return "escape rings"
    if ph == "swarm": return "escape swarm (balls multiply)"
    if ph == "plinko": return "multiplier plinko" if "gates" in p else "plinko bell curve"
    if ph == "breaker": return "break the core"
    if ph != "ray": return {"paint": "paint the picture", "teams": "teams / infection", "flagrace": "flag race", "split": "split to dust", "dominoes": "dominoes", "pendulum": "pendulum wave"}.get(ph, ph)
    if p.get("flip"): return "gravity flip"
    if p.get("multi"): return "spawn on hit"
    if "growth" in p: return "growing ball"
    if "accel" in p: return "speeding ball"
    return "guess the song"
def pub_date(num):
    t = status[num].get("scheduled_at"); return datetime.datetime.strptime(t, "%Y-%m-%d %H:%M").date() if t else None

rows = []
for n, v in cur["videos"].items():
    if n not in status or v.get("views") is None: continue
    pd = pub_date(n); age = (today - pd).days if pd else None
    pv = prev["videos"].get(n, {}).get("views") if prev else None
    rows.append({"n": n, "title": re.sub(r"\s*\|\s*Loop Physics #\d+", "", status[n]["title"]), "fmt": fmt_of(n), "views": v["views"], "age": age, "per_day": round(v["views"] / max(age, 1), 1) if age is not None else None,
                 "avg": v.get("avg_viewed_pct"), "comments": v.get("comments", 0), "ig_likes": v.get("ig_likes"), "gain": (v["views"] - pv) if pv is not None else None})
ranked = [r for r in rows if r["age"] is not None and r["age"] >= MIN_AGE]; young = [r for r in rows if r not in ranked]
med = statistics.median([r["views"] for r in ranked]) if ranked else 0
L = []; add = L.append
add("# Performance — which videos and formats work"); add("")
add(f"_Generated from `config/analytics_log.json` (snapshot {cur['date']}, {len(snaps)} snapshot(s)). Rebuild: `python tools/yt_snapshot.py` then `python tools/analytics_report.py`. Ranked = at least {MIN_AGE} days old._"); add("")
ch = cur.get("channel", {}); ig = cur.get("instagram", {})
add("## Channel now"); add("")
add(f"| Subscribers | Views (28 d) | Views (last 48 h) | Watch hours (28 d) | IG followers | Median views of ranked videos |"); add("|---|---|---|---|---|---|")
add(f"| {ch.get('subscribers', '?')} ({ch.get('subs_change_28d', '?')} in 28 d) | {ch.get('views_28d', '?')} | {ch.get('views_48h', '?')} | {ch.get('watch_hours_28d', '?')} | {ig.get('followers', '?')} | {int(med)} |"); add("")
add("## Videos ranked by views"); add("")
add("| # | Video | Format | Views | Age (d) | Views/day | Avg viewed % | Comments | IG likes | Gain since last snapshot |"); add("|---|---|---|---|---|---|---|---|---|---|")
for r in sorted(ranked, key=lambda r: -r["views"]):
    add(f"| {r['n']} | {r['title'][:46]} | {r['fmt']} | {r['views']:,} | {r['age']} | {r['per_day']} | {r['avg'] if r['avg'] is not None else '–'} | {r['comments']} | {r['ig_likes'] if r['ig_likes'] is not None else '–'} | {('+' + str(r['gain'])) if r['gain'] is not None else '–'} |")
if young:
    add(""); add(f"_Too new to rank (under {MIN_AGE} days): " + ", ".join(f"{r['n']} ({r['views']:,} views, {r['age']} d)" for r in sorted(young, key=lambda r: r['n'])) + "_")
add(""); add("## Formats compared"); add("")
add("| Format | Ranked videos | Median views | Best | Median avg viewed % | Verdict |"); add("|---|---|---|---|---|---|")
formats = {}
for r in ranked: formats.setdefault(r["fmt"], []).append(r)
verdicts = {}
for f, rs in sorted(formats.items(), key=lambda kv: -statistics.median([r["views"] for r in kv[1]])):
    m = statistics.median([r["views"] for r in rs]); avgs = [r["avg"] for r in rs if r["avg"] is not None]; best = max(rs, key=lambda r: r["views"])
    v = "NOT ENOUGH DATA (need %d)" % MIN_VIDEOS if len(rs) < MIN_VIDEOS else ("CONTINUE" if m >= med else "WATCH" if m >= med / 2 else "DROP-CANDIDATE")
    verdicts[f] = (v, m, len(rs))
    add(f"| {f} | {len(rs)} | {int(m):,} | {best['n']} ({best['views']:,}) | {round(statistics.median(avgs), 1) if avgs else '–'} | **{v}** |")
# ---------- Instagram ----------
igs = cur.get("instagram", {}); iv = [(n, v) for n, v in cur["videos"].items() if v.get("ig_likes") is not None and n in status]
if igs.get("followers") is not None or iv:
    add(""); add("## Instagram"); add("")
    pf = prev.get("instagram", {}).get("followers") if prev else None; fo = igs.get("followers")
    add(f"- **Followers:** {fo}" + (f" ({fo - pf:+d} since {prev['date']})" if pf is not None and fo is not None else "") + f" · posts: {igs.get('posts', '?')} · Reels matched to our videos: {len(iv)}")
    full = bool(igs.get("insights_available"))
    if not full: add("- Views, reach, saves and shares are **not available**: the access token lacks `instagram_manage_insights` (see `docs/INSTAGRAM_SETUP.md`). Likes and comments only; read plays in the Instagram app -> Professional dashboard.")
    def score(v): return (v.get("ig_likes") or 0) + 2 * (v.get("ig_comments") or 0) + 3 * (v.get("ig_saved") or 0) + 3 * (v.get("ig_shares") or 0)
    add(""); add("| # | Video | Format | Likes | Comments |" + (" Views | Reach | Saves | Shares | Avg watch (s) |" if full else "") + " Score | YouTube views |"); add("|---|---|---|---|---|" + ("---|---|---|---|---|" if full else "") + "---|---|")
    for n, v in sorted(iv, key=lambda x: -score(x[1])):
        yt = cur["videos"].get(n, {}).get("views")
        add(f"| {n} | {re.sub(r'\s*\|\s*Loop Physics #\d+', '', status[n]['title'])[:40]} | {fmt_of(n)} | {v.get('ig_likes')} | {v.get('ig_comments')} |" +
            (f" {v.get('ig_views', '–')} | {v.get('ig_reach', '–')} | {v.get('ig_saved', '–')} | {v.get('ig_shares', '–')} | {v.get('ig_avg_watch_s', '–')} |" if full else "") + f" {score(v)} | {yt if yt is not None else '–'} |")
    add(""); add("_Score = likes + 2 x comments" + (" + 3 x saves + 3 x shares" if full else "") + ". Small numbers: with only a handful of followers one like moves the ranking, so read Instagram as a rough signal until reach data exists._")
    byf = {}
    for n, v in iv: byf.setdefault(fmt_of(n), []).append(score(v))
    if byf:
        add(""); add("| Format on Instagram | Reels | Median score | Best |"); add("|---|---|---|---|")
        for f, sc in sorted(byf.items(), key=lambda kv: -statistics.median(kv[1])): add(f"| {f} | {len(sc)} | {statistics.median(sc)} | {max(sc)} |")
add(""); add("## What this means for the content plan"); add("")
if ranked:
    top = max(ranked, key=lambda r: r["views"]); low = min(ranked, key=lambda r: r["views"])
    add(f"- **Best video:** {top['n']} \"{top['title']}\" ({top['views']:,} views, {top['fmt']}). **Weakest:** {low['n']} ({low['views']:,}, {low['fmt']}).")
    enough = {f: v for f, v in verdicts.items() if v[2] >= MIN_VIDEOS}
    if len(enough) >= 2:
        bf = max(enough, key=lambda f: enough[f][1]); wf = min(enough, key=lambda f: enough[f][1])
        add(f"- **Formats with enough videos:** best median = {bf} ({int(enough[bf][1]):,}), lowest = {wf} ({int(enough[wf][1]):,}).")
    for f, (v, m, k) in verdicts.items():
        if v.startswith("NOT ENOUGH"): add(f"- {f}: only {k} ranked video(s): make {MIN_VIDEOS - k} more with different dials before judging it.")
        elif v == "CONTINUE": add(f"- {f}: **continue**, queue more variants (different shape, layers, speed, song, palette).")
        elif v == "WATCH": add(f"- {f}: **watch**, change the hook or packaging before making more.")
        else: add(f"- {f}: **drop candidate**, stop after the videos already scheduled unless a new angle is tried.")
    avg_all = [r["avg"] for r in ranked if r["avg"] is not None]
    if avg_all: add(f"- Viewers watch a median of **{round(statistics.median(avg_all), 1)}%** of each Short; a format with a low % has a weak first seconds or a slow middle.")
else: add("- No video is old enough to rank yet.")
add(""); add(NS); notes = ""
if OUT.exists():
    m = re.search(re.escape(NS) + r"(.*?)" + re.escape(NE), OUT.read_text(encoding="utf-8"), re.S); notes = m.group(1).strip("\n") if m else ""
add(notes or "(Claude / you: write the next-batch decisions here: which formats get more videos, which ideas from the comments go into the next batch file.)"); add(NE); add("")
OUT.write_text("\n".join(L), encoding="utf-8"); print(f"wrote {OUT.name}: {len(ranked)} ranked videos, {len(young)} too new, channel median {int(med)}")
