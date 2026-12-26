"""Find a seed whose animation tells the story we want (e.g. the ball escapes all rings at ~28 s), then bake it into the spec.
   python tools/seed_search.py v1/01_escape_five_rings --target 28 --seeds 120 --write
Needs spec.physics to expose debug().winSec. The video then loops seamlessly: duration = win + 3 s payoff + 1 s re-form."""
import argparse, json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).parent))
import qa

ap = argparse.ArgumentParser(); ap.add_argument("spec"); ap.add_argument("--target", type=float, default=28)
ap.add_argument("--seeds", type=int, default=100); ap.add_argument("--max-sec", type=float, default=60); ap.add_argument("--write", action="store_true"); ap.add_argument("--tail", type=float, default=4)
a = ap.parse_args()
qa.serve(8798)
res = []
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={"width": 405, "height": 720})
    for seed in range(1, a.seeds + 1):
        pg.goto(f"http://127.0.0.1:8798/player.html?spec={a.spec}&manual=1&seed={seed}")
        pg.wait_for_function("Engine.ready || Engine.error")
        win = None
        for _ in range(int(a.max_sec * 60 / 120)):
            pg.evaluate("Engine.advance(120)"); d = pg.evaluate("Engine.debug()")
            if d.get("nan") or d.get("outside"): win = None; break
            if d.get("winSec") is not None: win = d["winSec"]; break
        if win: res.append((abs(win - a.target), seed, win, d.get("bounces", d.get("hits", d.get("escaped")))))
    b.close()
res.sort()
print("best seeds (|dt|, seed, win sec, bounces):"); [print("  ", r) for r in res[:8]]
if a.write and res:
    _, seed, win, _ = res[0]
    p = Path(__file__).resolve().parent.parent / "specs" / f"{a.spec}.json"
    spec = json.loads(p.read_text(encoding="utf-8")); spec["seed"] = seed; spec["duration"] = round(win + a.tail, 2)
    p.write_text(json.dumps(spec, indent=2), encoding="utf-8"); print(f"wrote seed={seed} duration={spec['duration']}s to {p.name}")
