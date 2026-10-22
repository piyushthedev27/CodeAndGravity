"""Automated QA for engine specs (replaces 'run it 2-3 times and eyeball it').
   python tools/qa.py                 # every spec
   python tools/qa.py v4              # one version
   python tools/qa.py v4/07_pentagon_refract_v4 --frames 4000
Per spec: loads player in manual mode, steps N frames, and FAILS on: page/console errors, NaN, ball escaping the shape,
no bounces, blank/frozen canvas. Screenshots go to qa_out/ (gitignored) for a human or vision-model look."""
import argparse, functools, http.server, json, socketserver, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "qa_out"

def serve(port):
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    h.log_message = lambda *a, **k: None
    srv = socketserver.TCPServer(("127.0.0.1", port), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv

# non-black pixel count + hash of a coarse sample: detects blank and frozen output
PIX = """() => { const c = Engine.canvas, d = Engine.ctx.getImageData(0,0,c.width,c.height).data;
  let lit = 0, h = 0; for (let i = 0; i < d.length; i += 4*37) { if (d[i]+d[i+1]+d[i+2] > 30) lit++; h = (h*31 + d[i] + d[i+1]*3 + d[i+2]*7) | 0; }
  return {lit, h}; }"""

def check(page, name, frames):
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.on("console", lambda m: m.type == "error" and errs.append(m.text))
    page.goto(f"http://127.0.0.1:8799/player.html?spec={name}&manual=1")
    page.wait_for_function("Engine.ready || Engine.error", timeout=15000)
    if page.evaluate("Engine.error"):
        return [page.evaluate("Engine.error")], {}
    fails, shots, step = [], [], 60
    for f in range(0, frames, step):
        page.evaluate(f"Engine.advance({step})")
        dbg = page.evaluate("Engine.debug()")
        if dbg["nan"]: fails.append(f"NaN at frame {f}"); break
        if f in (120, 900, 3000) or f == (frames // step - 1) * step:
            page.screenshot(path=str(OUT / f"{name.replace('/', '_')}_{f}.png")); shots.append(page.evaluate(PIX))
    dbg = page.evaluate("Engine.debug()")
    if dbg.get("outside", 0): fails.append(f"ball outside shape for {dbg['outside']} frames")
    if "hits" in dbg and dbg["hits"] + dbg.get("cycles", 0) == 0: fails.append("no bounces happened")
    win = json.loads((ROOT / "specs" / f"{name}.json").read_text(encoding="utf-8")).get("qa", {}).get("winSec")
    if win:
        d2 = page.evaluate("Engine.debug()")
        if d2.get("winSec") is None or not win[0] <= d2["winSec"] <= win[1]: fails.append(f"story beat out of window {win}: winSec={d2.get('winSec')}")
    if shots and shots[0]["lit"] < 20: fails.append("blank canvas")
    if len({s["h"] for s in shots}) < 2: fails.append("canvas frozen between screenshots")
    return errs + fails, dbg

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("target", nargs="?", default=""); ap.add_argument("--frames", type=int, default=2400)
    a = ap.parse_args()
    names = sorted(p.relative_to(ROOT / "specs").with_suffix("").as_posix() for p in (ROOT / "specs").rglob("*.json") if a.target in p.as_posix())
    OUT.mkdir(exist_ok=True); serve(8799); bad = 0
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for n in names:
            pg = b.new_page(viewport={"width": 405, "height": 720})
            problems, dbg = check(pg, n, a.frames); pg.close()
            bad += bool(problems)
            print(("FAIL " if problems else "ok   ") + n, {k: dbg.get(k) for k in ("hits", "cycles", "outside")}, problems or "")
        b.close()
    print(f"\n{len(names) - bad}/{len(names)} passed"); sys.exit(1 if bad else 0)
