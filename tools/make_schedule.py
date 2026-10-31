"""Write docs/SCHEDULE.md: which videos are posted / scheduled on YouTube and Instagram, from config/status.v1.json.
   python tools/make_schedule.py            # reads the local status file
   python tools/make_schedule.py --origin   # reads origin/main (has the posts the GitHub workflow saved) -- run `git fetch` first
It reads the status file, not the platforms: a video marked 'posted' is one our tools recorded as posted. Times are India time (IST)."""
import json, re, subprocess, sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if "--origin" in sys.argv:
    raw = subprocess.run(["git", "show", "origin/main:config/status.v1.json"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True).stdout
    source = "origin/main"
else:
    raw = (ROOT / "config" / "status.v1.json").read_text(encoding="utf-8"); source = "local working copy"
S = json.loads(raw)
now = datetime.now(); F = "%Y-%m-%d %H:%M"
short = lambda t: re.sub(r"\s*[^\w\s?!)\]'\"-]+\s*$", "", t).strip()          # drop the trailing emoji
when = lambda s: datetime.strptime(s, F)
day = lambda s: when(s).strftime("%a %d %b %H:%M")

yt, ig = [], []
for k, v in sorted(S.items()):
    t = short(v["title"])
    sch = v.get("scheduled_at")
    if v.get("yt_id") and sch:
        state = "Live (time has passed)" if when(sch) <= now else "Scheduled"
        yt.append((k, t, day(sch), state, f"[open](https://www.youtube.com/shorts/{v['yt_id']})"))
    else:
        yt.append((k, t, "–", "**Not uploaded yet**", ""))
    slot = v.get("ig_slot")
    if v.get("ig_media_id"):
        ig.append((k, t, day(slot) if slot else "–", f"**Posted** {day(v['ig_posted_at'])}"))
    elif not slot:
        ig.append((k, t, "–", "No time set (will not post)"))
    elif when(slot) <= now:
        ig.append((k, t, day(slot), "**Due now / late** (check the GitHub Actions run)"))
    else:
        ig.append((k, t, day(slot), "Queued"))

n_yt_live = sum(r[3].startswith("Live") for r in yt); n_yt_sched = sum(r[3] == "Scheduled" for r in yt); n_yt_none = sum("Not uploaded" in r[3] for r in yt)
n_ig_posted = sum(r[3].startswith("**Posted") for r in ig); n_ig_q = sum(r[3] == "Queued" for r in ig); n_ig_none = sum(r[3].startswith("No time") for r in ig); n_ig_late = sum("Due now" in r[3] for r in ig)

up = [(when(r[2].split(" ", 1)[0] and S[r[0]]["scheduled_at"]), "YouTube", r[0], r[1]) for r in yt if r[3] == "Scheduled"]
up += [(when(S[r[0]]["ig_slot"]), "Instagram", r[0], r[1]) for r in ig if r[3] in ("Queued",) or "Due now" in r[3]]
up.sort()

L = [f"# Posting schedule — what is posted and what is coming", "",
     f"_Generated {now.strftime('%a %d %b %Y, %H:%M')} IST from `config/status.v1.json` ({source}). All times are India time (IST)._",
     "_It reads the status file, not the platforms themselves. Refresh it with `python tools/make_schedule.py --origin` after `git fetch`._", "",
     "## At a glance", "",
     f"| | Posted / live | Scheduled / queued | Waiting (no time set) |", "|---|---|---|---|",
     f"| **YouTube** ({len(yt)} videos) | {n_yt_live} live | {n_yt_sched} scheduled | {n_yt_none} not uploaded |",
     f"| **Instagram** ({len(ig)} videos) | {n_ig_posted} posted | {n_ig_q} queued{f', {n_ig_late} late' if n_ig_late else ''} | {n_ig_none} without a time |", "",
     "## Coming up next (both platforms, in time order)", "", "| When | Platform | # | Video |", "|---|---|---|---|"]
L += [f"| {d.strftime('%a %d %b %H:%M')} | {p} | {k} | {t} |" for d, p, k, t in up[:20]] or ["| – | – | – | nothing scheduled |"]
L += ["", "## YouTube", "", "| # | Video | Scheduled for | Status | Link |", "|---|---|---|---|---|"] + [f"| {a} | {b} | {c} | {d} | {e} |" for a, b, c, d, e in yt]
L += ["", "## Instagram (posted automatically by GitHub Actions at each time below)", "", "| # | Video | Planned time | Status |", "|---|---|---|---|"] + [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in ig]
L += ["", "## How to read this", "",
      "- **Live (time has passed)** — YouTube publishes at the scheduled time; check Studio to confirm.",
      "- **Instagram Queued** — posts by itself within ~30 min after the planned time (the cloud checks every 15 min; GitHub can be late).",
      "- **Not uploaded / No time set** — nothing will happen until you upload it (`tools/youtube_upload.py`) or set `ig_slot` in `config/status.v1.json` and merge to `main`.",
      "- **Due now / late** — the time passed but it is not posted: open GitHub → Actions → *Instagram due* and read the failed step (see `docs/INSTAGRAM_SETUP.md`).", ""]
(ROOT / "docs/SCHEDULE.md").write_text("\n".join(L), encoding="utf-8"); print("wrote docs/SCHEDULE.md", source)
