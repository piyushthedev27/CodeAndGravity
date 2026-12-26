"""Video factory: a batch file describes N variants of existing specs; this script makes them all (spec -> seed search -> QA -> render -> upload entries ->
Instagram file -> optional schedule slots) and prints one report.
   python tools/bulk_make.py batches/done/halloween.json                  # everything
   python tools/bulk_make.py batches/done/halloween.json --only 20 21     # some items (by the number you gave, or the next free one)
   python tools/bulk_make.py batches/done/halloween.json --no-render      # specs + seeds + QA only (fast check)
   python tools/bulk_make.py batches/done/halloween.json --slots auto     # also set ig_slot + plan_slot, two per day (12:30, 17:00) after the last used slot
   python tools/bulk_make.py batches/done/halloween.json --slots "2026-10-31 12:30,2026-10-31 17:00"
Batch file (JSON): {"items": [ {"base": "17_breaker_core", "name": "halloween_breaker", "title": "...", "hook": "...", "episode": 20,
   "target": 32, "params": {...}, "music": {...}, "colors": {...}, "meta": {"title": "...", "description": "...", "tags": [...], "hashtags": [...]}, "qa": {"winSec": [18, 60]}} ]}
 - "base" = an existing spec (specs/v1/<base>.json) to copy; everything given in the item overrides it (params/music/colors/meta are merged key by key).
 - "target" = the second at which the payoff should land (seed_search); omit to keep the base seed.
It never uploads anything: YouTube / the Instagram release stay manual steps (the report lists the files)."""
import argparse, copy, json, re, subprocess, sys
from datetime import datetime, timedelta
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent; VER = "v1"; SPECS = ROOT / "specs" / VER; PY = sys.executable
ap = argparse.ArgumentParser(); ap.add_argument("batch"); ap.add_argument("--only", nargs="*"); ap.add_argument("--no-render", action="store_true"); ap.add_argument("--slots")
a = ap.parse_args()
batch = json.loads(Path(a.batch).read_text(encoding="utf-8"))

def run(*cmd):
    r = subprocess.run([PY, *cmd], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"})
    return r.returncode, r.stdout + r.stderr

def next_number():
    return max([int(p.stem.split("_")[0]) for p in SPECS.glob("*.json")] + [0]) + 1

def merge(base, item):
    s = copy.deepcopy(base)
    for k, v in item.items():
        if k in ("base", "name", "target", "num"): continue
        if isinstance(v, dict) and isinstance(s.get(k), dict): s[k].update(v)
        else: s[k] = v
    return s

results = []
for item in batch["items"]:
    same = sorted((p for p in SPECS.glob("*.json") if p.stem.split("_", 1)[1] == item["name"]))                         # re-running a batch reuses the number of an item it already made
    num = int(item.get("num") or (same[0].stem.split("_")[0] if same else next_number()))
    if a.only and str(num) not in [str(int(x)) for x in a.only] and f"{num:02d}" not in a.only: continue
    stem = f"{num:02d}_{item['name']}"; row = {"num": f"{num:02d}", "stem": stem, "title": item.get("title", "?")}
    path = SPECS / f"{stem}.json"
    spec = merge(json.loads((SPECS / f"{item['base']}.json").read_text(encoding="utf-8")), item)
    spec.update(seed=1, duration=spec.get("duration", 30)) if "target" in item or not path.exists() else None
    path.write_text(json.dumps(spec, indent=2, ensure_ascii=False), encoding="utf-8")
    if "target" in item:                                                      # pick the seed whose payoff lands at the target second
        code, out = run("tools/seed_search.py", f"{VER}/{stem}", "--target", str(item["target"]), "--seeds", "60", "--max-sec", "70", "--write")
        m = re.search(r"wrote seed=(\d+) duration=([\d.]+)", out); row["seed"] = m.groups() if m else ("none found", "")
    dur = json.loads(path.read_text(encoding="utf-8"))["duration"]                  # QA only through the first loop (win + 2 s): a longer run reads later loops / the instant after a reset
    code, out = run("tools/qa.py", f"{VER}/{stem}", "--frames", str(max(600, int((dur - 2) // 1 * 60))))
    fail = next((l for l in out.splitlines() if l.startswith("FAIL")), "")
    row["qa"] = "ok" if code == 0 else "FAIL: " + (re.findall(r"\[(.*?)\]\s*$", fail) or [fail[:100] or "see qa.py output"])[0][:100]
    if code == 0 and not a.no_render:
        code, out = run("tools/render.py", f"{VER}/{stem}"); row["render"] = "ok" if code == 0 else "FAIL"
    results.append(row); print(row, flush=True)

if not results: raise SystemExit("nothing made")
code, out = run("tools/publish_prep.py", VER)                                  # status entries (titles, descriptions, tags)
status_path = ROOT / "config" / f"status.{VER}.json"; status = json.loads(status_path.read_text(encoding="utf-8"))
sys.path.insert(0, str(ROOT / "tools")); import instagram_publish as ig
for r in results:                                                              # the Instagram-ready mp4 (this is what goes into the ig-videos release)
    if r.get("render") == "ok": r["ig_file"] = ig.prepare(status[r["num"]]).name

if a.slots:
    if a.slots == "auto":
        used = [datetime.strptime(x, "%Y-%m-%d %H:%M") for v in status.values() for x in (v.get("scheduled_at"), v.get("ig_slot")) if x]
        day = (max(used).date() + timedelta(days=1)) if max(used).time() >= datetime.strptime("17:00", "%H:%M").time() else max(used).date()
        slots = [f"{day + timedelta(days=i // 2)} {('12:30', '17:00')[i % 2]}" for i in range(len(results))]
    else: slots = [x.strip() for x in a.slots.split(",")]
    for r, s in zip([r for r in results if r.get("render") == "ok"], slots):
        status[r["num"]].update(ig_slot=s, plan_slot=s); r["slot"] = s
    status_path.write_text(json.dumps(status, indent=4, ensure_ascii=False), encoding="utf-8")

print("\n=== REPORT ===")
for r in results: print(f"{r['num']} {r['title'][:46]:46} seed/dur {r.get('seed')}  qa {r['qa']}  render {r.get('render', '-')}  slot {r.get('slot', '-')}")
files = [r["ig_file"] for r in results if r.get("ig_file")]
if files: print("\nNext (manual): attach these to the ig-videos release:", ", ".join(files), "\nthen: python tools/youtube_upload.py v1 " + " ".join(r["num"] for r in results if r.get("render") == "ok") + "  (confirm first)")
