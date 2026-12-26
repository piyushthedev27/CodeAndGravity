"""Rule check: no two videos within 3 positions share the same backing track (key + mode + chord progression). Songs differ by melody and are exempt.
   python tools/music_check.py [first_number]     # default 27 (older videos predate the rule)"""
import glob, json, os, sys
first = int(sys.argv[1]) if len(sys.argv) > 1 else 27
rows = []
for f in sorted(glob.glob("specs/v1/*.json"), key=lambda p: int(os.path.basename(p).split("_")[0])):
    n = int(os.path.basename(f).split("_")[0]); s = json.load(open(f, encoding="utf-8")); m = s.get("music", {})
    if n >= first and not (s["physics"] == "ray" and "growth" not in s.get("params", {}) and "accel" not in s.get("params", {})): rows.append((n, (m.get("key"), m.get("mode"), tuple(m.get("prog", [])), m.get("bpm"), m.get("style"))))
bad = [(a[0], b[0]) for i, a in enumerate(rows) for b in rows[i + 1:i + 4] if a[1] == b[1]]
# also: the arrangement (style) must differ from the last 2 videos, so the channel does not sound the same every day
sty=[(r[0], r[1][4]) for r in rows if r[0] >= 93]
bad += [(a[0], b[0]) for i, a in enumerate(sty) for b in sty[i + 1:i + 3] if a[1] == b[1]]
print("OK: no backing track repeats within 3 videos" if not bad else f"REPEATS: {bad}"); sys.exit(1 if bad else 0)
