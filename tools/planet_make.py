"""Build one long 16:9 planet race: 16 worlds, 4 heats of 4 (top 2 go on), 2 semi-finals (top 2 go on), 1 final of 4. One soundtrack, chapters, thumbnail.
   python tools/planet_make.py race1 --plan        # only play the races and print the results, no video
   python tools/planet_make.py race1               # + render exports/long/long_race1.mp4 / .txt / _thumb.png
Each world has the same average speed; only its random gusts differ, so any world can win. For every race the closest finish out of --seeds tries is used."""
import argparse, base64, json, random, socket, subprocess, sys, wave
from pathlib import Path
import imageio_ffmpeg
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).parent))
import qa
ROOT = Path(__file__).resolve().parent.parent; SPECS = ROOT / "specs"; FF = imageio_ffmpeg.get_ffmpeg_exe(); FPS = 60; SR = 44100
ap = argparse.ArgumentParser(); ap.add_argument("name"); ap.add_argument("--plan", action="store_true"); ap.add_argument("--seeds", type=int, default=40); ap.add_argument("--title"); ap.add_argument("--shorts", type=int)
a = ap.parse_args()
BODIES = [("Mercury", "#b5b5b5", 0.7), ("Venus", "#e8c27a", 0.95), ("Earth", "#4C9BE8", 1), ("Mars", "#E8603C", 0.8), ("Jupiter", "#d8a878", 1.45), ("Saturn", "#e6cf8a", 1.2, 1), ("Uranus", "#7FE0E8", 1.05),
          ("Neptune", "#4A6CF0", 1.05), ("Pluto", "#c9a58a", 0.65), ("Moon", "#d9d9d9", 0.75), ("Ceres", "#8d8478", 0.65), ("Io", "#F0D84A", 0.75), ("Europa", "#e8dcc8", 0.75), ("Titan", "#E8A040", 0.9),
          ("Ganymede", "#a89c90", 0.9), ("Halley's Comet", "#9CF0FF", 0.7)]
B = [{"name": b[0], "color": b[1], "size": b[2], "ring": len(b) > 3} for b in BODIES]
BASE = {"theme": "loop", "seed": 1, "end": "loop", "look": "clean", "size": [1920, 1080], "colors": {"bg": "#000000", "rings": ["#7CFFCB", "#4CC9F0"]}, "bg": {"top": "#070a18", "bottom": "#000000"}}
BPM = 100; BAR = 60 / BPM * 4; PROG = ["Dm", "Am", "F", "C"]; STYLE = ["music-box", "keys", "pulse"]
OUT = SPECS / "long" / a.name; OUT.mkdir(parents=True, exist_ok=True); [p.unlink() for p in OUT.glob("*.json")]
(ROOT / "exports" / "long").mkdir(parents=True, exist_ok=True)
scenes = []; bars = 0; RACES = []
def scene(title, params, seconds, rnd, chapter=None, seed=1):
    """seconds is rounded UP to whole bars, so every cut is on the beat"""
    global bars
    n = max(1, int(-(-seconds // BAR))); k = bars % 4; i = len(scenes)
    s = {**BASE, "title": title, "physics": "planetrace", "seed": seed, "duration": round(n * BAR, 4), "params": params,
         "music": {"bpm": BPM, "key": "D", "mode": "minor", "prog": PROG[k:] + PROG[:k], "drums": "soft", "arp": False, "style": STYLE[rnd]}}
    (OUT / f"{i:02d}.json").write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8"); scenes.append({"i": i, "bar": bars, "bars": n, "round": rnd, "chapter": chapter, "spec": s}); bars += n
with socket.socket() as _s: _s.bind(("127.0.0.1", 0)); PORT = _s.getsockname()[1]
qa.serve(PORT); pw = sync_playwright().start(); br = pw.chromium.launch(); pg = br.new_page(viewport={"width": 960, "height": 540})
def open_spec(i, q=""):
    pg.goto(f"http://127.0.0.1:{PORT}/player.html?spec=long/{a.name}/{i:02d}&manual=1{q}"); pg.wait_for_function("window.Engine && (Engine.ready || Engine.error)")
    if pg.evaluate("Engine.error"): raise SystemExit(pg.evaluate("Engine.error"))
RUN = "()=>{let d;for(let i=0;i<3000;i++){Engine.sim.update();Engine.frame++;d=Engine.sim.debug();if(d.winFrame!==null)break}return d}"
HOLD = round(BAR * 60)
def race(ids, adv, title, rnd, n):
    """play the race with many seeds, keep the closest finish (a photo finish of at least 0.1 s, so it is clear who was first)"""
    global bars
    par = {"bodies": [B[i] for i in ids], "adv": adv, "T": 15, "hold": HOLD}; keep = bars
    scene(title, par, 20, rnd, title); sc = scenes[-1]; got = []; base = sum(map(ord, a.name)) * 1000 + n * 97
    for seed in range(base, base + a.seeds):
        open_spec(sc["i"], f"&seed={seed}"); d = pg.evaluate(RUN)
        if d["winFrame"] is not None and d["gap"] >= 6: got.append((d["gap"], -d["leadChanges"], seed, d["winSec"], d["order"]))
    if not got: raise SystemExit("no close race found: use a larger --seeds")
    gap, lc, seed, w, order = min(got); scenes.pop(); bars = keep
    scene(title, par, w + (5 if adv == 1 else 2.5) + BAR, rnd, title, seed)
    RACES.append({"title": title, "ids": ids, "w": w, "spec": scenes[-1]["spec"]})
    top = [ids[k] for k in order[:adv]]; names = " and ".join(B[i]["name"] for i in top)
    scenes[-1]["chapter"] = f"{title}: " + ", ".join(B[i]["name"] for i in ids) + " race"
    print(f"  {title}: {names} {'win' if adv == 1 else 'go through'} at {w:.1f}s, gap {gap / 60:.2f}s, lead changed {-lc} times", flush=True); return top
def board(title, ids, rnd, sec, champ=False, ch=None): scene(title, {"bodies": B, "board": {"ids": ids, "champ": champ}}, sec, rnd, ch)
rnd = random.Random(a.name); draw = list(range(16)); rnd.shuffle(draw)
board("16 worlds. 1 winner. Pick yours!", draw, 0, 6, ch="Pick your world")
semi = []
for h in range(4): semi += race(draw[4 * h:4 * h + 4], 2, f"Heat {h + 1}", 0, h)
board("The semi-finals!", semi, 1, 4.8)
fin = []
for h in range(2): fin += race(semi[4 * h:4 * h + 4], 2, f"Semi-final {h + 1}", 1, 4 + h)
board("The final!", fin, 2, 4.8)
champ = race(fin, 1, "Final", 2, 6)[0]
board(f"{B[champ]['name']} is the champion!", [champ], 2, 7, True, "The champion")
total = bars * BAR; title = a.title or "16 Worlds Race: Which Planet Wins?"
stamp = lambda t: f"{int(t // 60)}:{int(t % 60):02d}"
desc = "16 worlds, from Mercury to Halley's Comet, race along a lane. They all have the same average speed, but each gets its own random gusts, so any world can win. Four heats, two semi-finals and a final. Which world did you pick?\n\n"
ch, prev = [], -99          # YouTube needs the first chapter at 0:00 and every chapter at least 10 s long, so short scenes join the next one
for s in scenes:
    t = s["bar"] * BAR
    if not s["chapter"]: continue
    if t - prev >= 10 or not ch: ch.append((t, s["chapter"])); prev = t
    else: ch[-1] = (ch[-1][0], ch[-1][1] + ", then " + s["chapter"])
if total - ch[-1][0] < 10: ch.pop()
desc += "\n".join(f"{stamp(t)} {c}" for t, c in ch) + "\n\nAll worlds follow the same rules. I choose close finishes, so the end is exciting. This is a simulation, not real orbits or real speeds.\n\nPlay the simulations: https://www.codeandgravity.me\n\n#planets #space #simulation"
(ROOT / "exports" / "long" / f"long_{a.name}.txt").write_text(desc, encoding="utf-8")
print(f"{title}\n{stamp(total)} long, {len(scenes)} scenes, champion: {B[champ]['name']}")
LONG_URL = "https://youtu.be/7U-3XbbFoy8"       # the scheduled long video; its link works once it is public
if a.shorts:                                    # Heat 1, Heat 2 and the Final as vertical Shorts: the same races (same seeds), no wait at the start
    STY = ["keys", "ambient", "pulse"]
    for k, r in enumerate([RACES[0], RACES[1], RACES[-1]]):
        n = a.shorts + k; q = json.loads(json.dumps(r["spec"])); q.pop("size"); par = q["params"]
        par.update(hold=0, x0=140, x1=880, top=470, bottom=1560, titleY=330, ts=0.78, labelAbove=1)
        nm = [B[i]["name"].replace("Halley's ", "") for i in r["ids"]]; title = ", ".join(nm[:3]) + f" or {nm[3]}?"
        q.update(title="Which world wins?", duration=round(r["w"] + 3, 2), qa={"winSec": [5, 25]}, episode=n, music={**q["music"], "style": STY[k]},
                 meta={"title": title, "description": "Four worlds race along a lane. They all have the same average speed, but random gusts decide who wins.\n\nWho did you pick?\n\nFull race (2:58): " + LONG_URL,
                       "tags": ["planet race", "space", "guess the winner", "simulation"], "hashtags": ["#planets", "#shorts", "#satisfying"]})
        (SPECS / "v1" / f"{n}_planetrace_{r['title'].lower().replace(' ', '')}.json").write_text(json.dumps(q, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"  Short {n}: {title}")
if a.plan: br.close(); pw.stop(); raise SystemExit
import numpy as np
mix = np.zeros((int(total * SR) + SR * 3, 2), np.float32)
audio = lambda m: np.frombuffer(base64.b64decode(pg.evaluate(f"Engine.renderAudio('{m}')")), np.int16).reshape(-1, 2).astype(np.float32) / 32768
frame = 0; silent = ROOT / "exports" / "long" / f"long_{a.name}.video.mp4"
enc = subprocess.Popen([FF, "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", str(silent)], stdin=subprocess.PIPE)
for s in scenes:
    open_spec(s["i"]); end = round((s["bar"] + s["bars"]) * BAR * FPS)
    while frame < end: pg.evaluate("Engine.advance(1)"); enc.stdin.write(base64.b64decode(pg.evaluate("Engine.canvas.toDataURL('image/jpeg',0.93)").split(",", 1)[1])); frame += 1
    e = audio("events"); o = round(s["bar"] * BAR * SR); mix[o:o + len(e)] += e
    print(f"  scene {s['i'] + 1}/{len(scenes)} done", flush=True)
enc.stdin.close(); enc.wait()
for r in range(3):
    part = [s for s in scenes if s["round"] == r]; b0 = part[0]["bar"]; n = part[-1]["bar"] + part[-1]["bars"] - b0
    for st, vol in ((None, 1.0), ("ambient", 1.6)):          # the round's band, plus a soft pad under it so there are no silent gaps
        open_spec(part[0]["i"]); pg.evaluate(f"Engine.spec.duration = {n * BAR + 0.7}")
        if st: pg.evaluate(f"Engine.spec.music.style = '{st}'")
        m = audio("music") * vol; o = round(b0 * BAR * SR); mix[o:o + len(m)] += m[:len(mix) - o]
mix = mix[:int(total * SR)]; k = int(1.5 * SR); mix[-k:] *= np.linspace(1, 0, k)[:, None]; mix *= min(1, 0.9 / max(np.abs(mix).max(), 1e-6))
wav = ROOT / "exports" / "long" / f"long_{a.name}.wav"
with wave.open(str(wav), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
out = ROOT / "exports" / "long" / f"long_{a.name}.mp4"
subprocess.run([FF, "-y", "-loglevel", "error", "-i", str(silent), "-i", str(wav), "-c:v", "copy", "-af", "loudnorm=I=-15:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
silent.unlink(); wav.unlink()
# thumbnail: eight worlds in two rows with a text band between them; it must not give away the winner
pg.set_viewport_size({"width": 1280, "height": 720})
pg.set_content("<body style='margin:0;background:#04060f'><canvas id=c width=1280 height=720></canvas>")
pg.evaluate("""(bs) => { const x = document.getElementById('c').getContext('2d'); let s = 5; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
 for (let i = 0; i < 160; i++) { x.fillStyle = `rgba(255,255,255,${0.2 + rnd() * 0.6})`; x.fillRect(rnd() * 1280, rnd() * 720, 2, 2); }
 bs.forEach((b, k) => { const cx = 160 + (k % 4) * 320, cy = k < 4 ? 130 : 590, r = 80 * b.size; x.shadowBlur = 40; x.shadowColor = b.color; x.fillStyle = b.color; x.beginPath(); x.arc(cx, cy, r, 0, 6.2832); x.fill(); x.shadowBlur = 0;
   if (b.ring) { x.strokeStyle = 'rgba(240,220,170,0.9)'; x.lineWidth = r * 0.16; x.beginPath(); x.ellipse(cx, cy, r * 1.85, r * 0.5, -0.35, 0, 6.2832); x.stroke(); } });
 x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = "900 118px 'Arial Black',Arial,sans-serif"; x.lineWidth = 30; x.lineJoin = 'round'; x.strokeStyle = '#000';
 [['16 WORLDS', 300, '#fff'], ['1 WINNER', 420, '#FFD166']].forEach(([t, y, c]) => { x.strokeText(t, 640, y, 1240); x.fillStyle = c; x.fillText(t, 640, y, 1240); }); }""", [B[i] for i in (2, 4, 5, 6, 3, 7, 9, 13)])
pg.screenshot(path=str(ROOT / "exports" / "long" / f"long_{a.name}_thumb.png")); br.close(); pw.stop()
print(f"done: {out}  ({out.stat().st_size / 1e6:.0f} MB)")
