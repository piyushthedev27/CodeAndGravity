"""Build one long 16:9 flag tournament (8 or 16 countries): matches, bracket scenes, one continuous soundtrack, chapters and thumbnail.
   python tools/tournament_make.py cup1 62 65 68 74 76 78 84 89            # a number = a flag video that already exists, a name = a file in specs/flags/, in draw order (1st plays 2nd, 3rd plays 4th ...)
   python tools/tournament_make.py cup1 ... --plan                         # only play the matches and print the results, no video
   python tools/tournament_make.py cup1 ... --shorts 101                   # also write each match as a vertical Short spec: 101, 102, ...
Result: exports/long/long_<name>.mp4, .txt (description with chapters), _thumb.png. Scenes are kept in specs/long/<name>/."""
import argparse, base64, json, random, socket, subprocess, sys, wave
from pathlib import Path
import imageio_ffmpeg
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).parent))
import qa
ROOT = Path(__file__).resolve().parent.parent; SPECS = ROOT / "specs"; FF = imageio_ffmpeg.get_ffmpeg_exe(); FPS = 60; SR = 44100
ap = argparse.ArgumentParser(); ap.add_argument("name"); ap.add_argument("flags", nargs="+"); ap.add_argument("--plan", action="store_true"); ap.add_argument("--shorts", type=int); ap.add_argument("--seeds", type=int, default=60); ap.add_argument("--title")
a = ap.parse_args(); N = len(a.flags)
if N not in (8, 16): raise SystemExit("give 8 or 16 flags")
def flag(n):
    if not n.isdigit(): return json.loads((SPECS / "flags" / f"{n.lower()}.json").read_text(encoding="utf-8"))   # specs/flags/jordan.json
    p = json.loads(next((SPECS / "v1").glob(f"{n}_*.json")).read_text(encoding="utf-8"))["params"]; return {"name": p["done"], "image": p["image"], "legend": p["legend"]}
F = [flag(n) for n in a.flags]; size = {(len(f["image"]), len(f["image"][0])) for f in F}
if len(size) > 1: raise SystemExit(f"all flags need the same number of squares, or the race is unfair: {[(f['name'], len(f['image'][0]), len(f['image'])) for f in F]}")
BPM = 110; BAR = 60 / BPM * 4
# every round has its own band in the same key and tempo, so the music grows but never restarts
STYLE = {8: ["keys", "guitar", "pulse"], 16: ["music-box", "keys", "guitar", "pulse"]}[N]; PROG = ["Am", "F", "C", "G"]
NAMES = {2: "Final", 4: "Semi-final", 8: "Quarter-final", 16: "Round of 16"}
BASE = {"theme": "loop", "seed": 1, "end": "loop", "look": "clean", "size": [1920, 1080], "colors": {"bg": "#000000", "rings": ["#7CFFCB", "#4CC9F0"]}, "bg": {"top": "#07080d", "bottom": "#000000"}}
OUT = SPECS / "long" / a.name; OUT.mkdir(parents=True, exist_ok=True); [p.unlink() for p in OUT.glob("*.json")]
(ROOT / "exports" / "long").mkdir(parents=True, exist_ok=True)
scenes = []; bars = 0; WIN = []
def scene(kind, title, params, seconds, rnd, chapter=None, seed=1):
    """seconds is rounded UP to whole bars, so every cut is on the beat"""
    global bars
    n = max(1, int(-(-seconds // BAR))); k = bars % 4; i = len(scenes)
    s = {**BASE, "title": title, "physics": kind, "seed": seed, "duration": round(n * BAR, 4), "params": params,
         "music": {"bpm": BPM, "key": "A", "mode": "minor", "prog": PROG[k:] + PROG[:k], "drums": "soft", "arp": False, "style": STYLE[min(rnd, len(STYLE) - 1)]}}
    (OUT / f"{i:02d}.json").write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8"); scenes.append({"i": i, "bar": bars, "bars": n, "round": rnd, "chapter": chapter, "spec": s}); bars += n
    return s
with socket.socket() as _s: _s.bind(("127.0.0.1", 0)); PORT = _s.getsockname()[1]   # any free port
qa.serve(PORT); pw = sync_playwright().start(); br = pw.chromium.launch(); pg = br.new_page(viewport={"width": 960, "height": 540})
def open_spec(i, q=""):
    pg.goto(f"http://127.0.0.1:{PORT}/player.html?spec=long/{a.name}/{i:02d}&manual=1{q}"); pg.wait_for_function("window.Engine && (Engine.ready || Engine.error)")
    if pg.evaluate("Engine.error"): raise SystemExit(pg.evaluate("Engine.error"))
RUN = "()=>{let d;for(let i=0;i<2400;i++){Engine.sim.update();Engine.frame++;d=Engine.sim.debug();if(d.winFrame!==null)break}return d}"
HOLD = round(BAR * 60)                                                       # one bar to pick a side before the balls move
def play(x, y, rnd, m, last):
    """same rules for both flags; a coin (not the maker) decides which side wins, then the closest such race is used"""
    global bars
    par = {"flags": [F[x], F[y]], "cell": 32, "wide": 1, "top": 190, "gap": 56, "every": 63 if last else 56, "speed": 8 if last else 9, "ballR": 18, "hold": HOLD, "winHold": 9999, "pull": 0.3}
    title = NAMES[2 * (N // 2 ** (rnd + 1))] + ("" if last else f", match {m + 1}" if rnd == 0 and N == 16 else f" {m + 1}"); keep = bars
    s = scene("flagrace", title, par, 20, rnd, f"{title}: {nice(F[x]['name'])} vs {nice(F[y]['name'])}"); sc = scenes[-1]
    # own seed range per match: the race ignores colours, so shared seeds would replay the same race
    side = random.Random(f"{a.name}{rnd}{m}").randint(0, 1); base = hash_(a.name) * 100000 + (rnd * 20 + m) * 1000 + 1; got = []
    for seed in range(base, base + a.seeds):
        open_spec(sc["i"], f"&seed={seed}"); d = pg.evaluate(RUN)
        if d["winFrame"] is not None and d["margin"] >= 1 and d["winner"] == side: got.append((d["margin"], -d["leadChanges"], seed, d["winSec"]))
    if not got: raise SystemExit("no close race found: use a larger --seeds")
    g, lc, seed, w = min(got); scenes.pop(); bars = keep
    scene("flagrace", title, par, w + 1.5, rnd, sc["chapter"], seed); win = (x, y)[side]
    WIN.append(w); print(f"  {sc['chapter']}: {nice(F[win]['name'])} wins at {w:.1f}s, {g} squares ahead, lead changed {-lc} times", flush=True); return win
nice = lambda s: s if len(s) <= 3 else s.title()                               # USA stays USA
def hash_(t):
    h = 0
    for c in t: h = (h * 131 + ord(c)) % 1000003
    return h % 9000
rounds = [list(range(N))]; R = {8: 3, 16: 4}[N]; matches = []
board = lambda title, reveal, nxt, sec, rnd, ch=None: scene("bracket", title, {"flags": F, "rounds": [r[:] for r in rounds], "reveal": reveal, "next": nxt}, sec, rnd, ch)
board(f"{N} countries. 1 champion. Pick yours!", -1, [], 4.3, 0, "Pick your country")
for r in range(R):
    cur, nxt = rounds[r], []
    for m in range(len(cur) // 2):
        x, y = cur[2 * m], cur[2 * m + 1]; w = play(x, y, r, m, r == R - 1); nxt.append(w); matches.append((x, y, {**scenes[-1]["spec"], "_win": WIN[-1]}))
    rounds.append(nxt)
    if r < R - 1: board({2: "The final!", 4: "The semi-finals!", 8: "The quarter-finals!"}[len(nxt)], r + 1, nxt, 4.3, r + 1)
champ = F[rounds[-1][0]]["name"]; board(f"{champ} is the champion!", -1, [], 6.5, R - 1, "The champion")
total = bars * BAR; title = a.title or f"{N} Countries, 1 Champion: Which Flag Fills First?"
stamp = lambda t: f"{int(t // 60)}:{int(t % 60):02d}"
desc = f"{N} flags, one bouncing ball each. Every square a ball touches lights up, and more lit squares means more balls. The first full flag goes through. Which country did you pick?\n\n"
# YouTube needs the first chapter at 0:00 and every chapter at least 10 s long, so short scenes join the next one
ch, prev = [], -99
for s in scenes:
    t = s["bar"] * BAR
    if not s["chapter"]: continue
    if t - prev >= 10 or not ch: ch.append((t, s["chapter"])); prev = t
    else: ch[-1] = (ch[-1][0], ch[-1][1] + ", then " + s["chapter"])
if total - ch[-1][0] < 10: ch.pop()
desc += "\n".join(f"{stamp(t)} {c}" for t, c in ch) + "\n\nAll flags follow the same rules. I choose close races, so the end is exciting. The simulation is written in code.\n\nPlay the simulations: https://www.codeandgravity.me\n\n#flags #countries #simulation"
(ROOT / "exports" / "long" / f"long_{a.name}.txt").write_text(desc, encoding="utf-8")
print(f"{title}\n{stamp(total)} long, {len(scenes)} scenes, champion: {champ}")
if a.shorts:
    for k, (x, y, s) in enumerate(matches):
        n = a.shorts + k; X, Y = nice(F[x]["name"]), nice(F[y]["name"]); q = json.loads(json.dumps(s)); q.pop("size"); w = q.pop("_win") - BAR; par = q["params"]; [par.pop(z) for z in ("wide", "top", "gap", "hold")]; par["winHold"] = 45
        q.update(title=f"{X} or {Y}: who fills first?", duration=round(w + 0.85, 2), qa={"winSec": [5, 25]}, episode=n, meta={"title": f"{X} or {Y}? Pick one", "description": f"{X} and {Y} start with one ball each. More lit squares means more balls. The first full flag wins.\n\nWho did you pick?", "tags": ["flag race", X.lower(), Y.lower(), "guess the winner", "simulation"], "hashtags": ["#flags", "#shorts", "#satisfying"]})
        q["music"]["style"] = ["keys", "ambient", "guitar", "pulse", "strings", "music-box"][k % 6]   # a different arrangement for each Short (music_check rule)
        (SPECS / "v1" / f"{n}_flagrace_{X}_{Y}.json".lower().replace(" ", "_")).write_text(json.dumps(q, indent=2, ensure_ascii=False), encoding="utf-8")
if a.plan: br.close(); pw.stop(); raise SystemExit
# picture + ball sounds, scene by scene; then one music track per round, laid under the whole video
import numpy as np
mix = np.zeros((int(total * SR) + SR * 3, 2), np.float32); vids = []
audio = lambda m: np.frombuffer(base64.b64decode(pg.evaluate(f"Engine.renderAudio('{m}')")), np.int16).reshape(-1, 2).astype(np.float32) / 32768
frame = 0
silent = ROOT / "exports" / "long" / f"long_{a.name}.video.mp4"
enc = subprocess.Popen([FF, "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", str(silent)], stdin=subprocess.PIPE)
for s in scenes:
    open_spec(s["i"]); end = round((s["bar"] + s["bars"]) * BAR * FPS)
    while frame < end: pg.evaluate("Engine.advance(1)"); enc.stdin.write(base64.b64decode(pg.evaluate("Engine.canvas.toDataURL('image/jpeg',0.93)").split(",", 1)[1])); frame += 1
    e = audio("events"); o = round(s["bar"] * BAR * SR); mix[o:o + len(e)] += e
    print(f"  scene {s['i'] + 1}/{len(scenes)} done", flush=True)
enc.stdin.close(); enc.wait()
for r in range(R):
    part = [s for s in scenes if s["round"] == r]; b0 = part[0]["bar"]; n = part[-1]["bar"] + part[-1]["bars"] - b0
    for st, vol in ((None, 1.0), ("ambient", 1.6)):                          # the round's band, plus a soft pad under it so there are no silent gaps
        open_spec(part[0]["i"]); pg.evaluate(f"Engine.spec.duration = {n * BAR + 0.7}")
        if st: pg.evaluate(f"Engine.spec.music.style = '{st}'")
        m = audio("music") * vol; o = round(b0 * BAR * SR); mix[o:o + len(m)] += m[:len(mix) - o]
mix = mix[:int(total * SR)]; k = int(1.5 * SR); mix[-k:] *= np.linspace(1, 0, k)[:, None]; mix *= min(1, 0.9 / max(np.abs(mix).max(), 1e-6))
wav = ROOT / "exports" / "long" / f"long_{a.name}.wav"
with wave.open(str(wav), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
out = ROOT / "exports" / "long" / f"long_{a.name}.mp4"
subprocess.run([FF, "-y", "-loglevel", "error", "-i", str(silent), "-i", str(wav), "-c:v", "copy", "-af", "loudnorm=I=-15:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
silent.unlink(); wav.unlink()
# thumbnail: six half-filled flags with a text band between them. Readable at phone size, and it must not give away the winner
pg.set_viewport_size({"width": 1280, "height": 720})
pg.set_content("<body style='margin:0;background:#000'><canvas id=c width=1280 height=720></canvas>")
pg.evaluate("""([fl, n]) => { const x = document.getElementById('c').getContext('2d'); let s = 7; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
 fl.forEach((F, k) => { const u = 420 / 28, v = 262 / 18, x0 = (k % 3) * 430, y0 = (k > 2) * 458; F.image.forEach((r, j) => [...r].forEach((ch, i) => { const lit = i + j * 0.8 + rnd() * 7 < 27 || k % 2; x.globalAlpha = lit ? 1 : 0.2; x.fillStyle = F.legend[ch]; x.fillRect(x0 + i * u, y0 + j * v, u - 0.8, v - 0.8); })); });
 x.globalAlpha = 1; x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = "900 118px 'Arial Black',Arial,sans-serif"; x.lineWidth = 30; x.lineJoin = 'round'; x.strokeStyle = '#000';
 [[`${n} COUNTRIES`, 310, '#fff'], ['1 CHAMPION', 414, '#FFD166']].forEach(([t, y, c]) => { x.strokeText(t, 640, y, 1240); x.fillStyle = c; x.fillText(t, 640, y, 1240); }); }""", [[F[i] for i in range(6)], N])
pg.screenshot(path=str(ROOT / "exports" / "long" / f"long_{a.name}_thumb.png")); br.close(); pw.stop()
print(f"done: {out}  ({out.stat().st_size / 1e6:.0f} MB)")
