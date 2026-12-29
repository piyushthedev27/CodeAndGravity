"""Make a flag-race spec from two flag videos that already exist, and pick the closest race.
   python tools/flagrace_make.py 98 65 74            # video 98 = flag of video 65 vs flag of video 74
   python tools/flagrace_make.py 99 76 78 --seeds 120
Then: python tools/qa.py v1/98 --frames 600   and   python tools/render.py v1/<the name it prints>"""
import argparse, json, random, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).parent))
import qa

ROOT = Path(__file__).resolve().parent.parent; SPECS = ROOT / "specs" / "v1"
ap = argparse.ArgumentParser(); ap.add_argument("num", type=int); ap.add_argument("a"); ap.add_argument("b"); ap.add_argument("--seeds", type=int, default=100); a = ap.parse_args()

def flag(n):
    if not n.isdigit(): return json.loads((ROOT / "specs" / "flags" / f"{n.lower()}.json").read_text(encoding="utf-8"))   # a name = specs/flags/<name>.json
    p = json.loads(next(SPECS.glob(f"{n}_*.json")).read_text(encoding="utf-8"))["params"]
    return {"name": p["done"], "image": p["image"], "legend": p["legend"]}
MUSIC = [("music-box", "A", "minor", ["Am", "F", "C", "G"], 110), ("guitar", "D", "major", ["D", "Bm", "G", "A"], 104), ("keys", "E", "minor", ["Em", "C", "G", "D"], 98),
         ("pulse", "C", "minor", ["Cm", "Ab", "Eb", "Bb"], 112), ("strings", "G", "major", ["G", "Em", "C", "D"], 100)]   # different sound per video
style, key, mode, prog, bpm = MUSIC[a.num % len(MUSIC)]
A, B = flag(a.a), flag(a.b); x, y = A["name"].title(), B["name"].title()
name = f"{a.num}_flagrace_{x}_{y}".lower().replace(" ", "_"); path = SPECS / f"{name}.json"
spec = {"title": f"{x} or {y}: who fills first?", "theme": "loop", "physics": "flagrace", "seed": 1, "duration": 9, "end": "loop", "look": "clean",
        "colors": {"bg": "#000000", "rings": ["#7CFFCB", "#4CC9F0"]}, "bg": {"top": "#07080d", "bottom": "#000000"},
        "params": {"flags": [A, B]}, "qa": {"winSec": [5, 13]},
        "music": {"bpm": bpm, "key": key, "mode": mode, "prog": prog, "drums": "soft", "arp": False, "style": style},
        "meta": {"title": f"{x} or {y}? Pick one", "description": f"{x} and {y} start with one ball each. More lit squares means more balls. The first full flag wins.\n\nWho did you pick?",
                 "tags": ["flag race", x.lower(), y.lower(), "guess the winner", "simulation"], "hashtags": ["#flags", "#shorts", "#satisfying"]}, "episode": a.num}
save = lambda: path.write_text(json.dumps(spec, indent=2, ensure_ascii=False), encoding="utf-8")
save(); qa.serve(8796); res = []
RUN = "()=>{let d;for(let i=0;i<1500;i++){Engine.sim.update();Engine.frame++;d=Engine.sim.debug();if(d.winFrame!==null)break}return d}"
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page()
    # the race does not depend on the colours, so every video number searches its own seeds: otherwise all pairs would play the same race
    for seed in range(a.num * 1000 + 1, a.num * 1000 + 1 + a.seeds):
        pg.goto(f"http://127.0.0.1:8796/player.html?spec=v1/{name}&manual=1&seed={seed}"); pg.wait_for_function("window.Engine && (Engine.ready || Engine.error)")
        if pg.evaluate("Engine.error"): raise SystemExit(pg.evaluate("Engine.error"))
        d = pg.evaluate(RUN)
        if d["winSec"] and d["margin"] >= 1: res.append((d["margin"], -d["leadChanges"], seed, d["winSec"], d["winner"]))
    b.close()
side = random.Random(a.num).randint(0, 1)                       # top or bottom flag wins: mixed per video, so viewers cannot learn a pattern
res = sorted(r for r in res if r[4] == side)                  # closest finish first (never a tie), then most changes of the lead
for r in res[:5]: print(f"  seed {r[2]}: {[x, y][r[4]]} wins at {r[3]:.1f}s, {r[0]} squares ahead, lead changed {-r[1]} times")
spec["seed"] = res[0][2]; spec["duration"] = round(res[0][3] + 0.85, 2); save()
print(f"wrote specs/v1/{name}.json  seed {spec['seed']}  {spec['duration']}s")
