"""Deterministic offline render: spec -> mp4 (h264 + aac). No real-time recording, no dropped frames, identical every run.
   python tools/render.py v1/01_escape_five_rings            # -> exports/short/v1_01_escape_five_rings.mp4
   python tools/render.py v4/07_pentagon_refract_v4 --fps 60 --seconds 10
Frames: the page is stepped at a fixed 60 Hz (Engine.advance) and the canvas grabbed as JPEG -> piped to ffmpeg.
Audio: Engine.renderAudio() replays the theme bed + logged sfx events into an OfflineAudioContext."""
import argparse, base64, json, subprocess, sys, time, wave
from pathlib import Path
import imageio_ffmpeg
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).parent))
import qa

ROOT = Path(__file__).resolve().parent.parent
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

def render(name, fps=60, seconds=None, out=None, crf=18):
    spec = json.loads((ROOT / "specs" / f"{name}.json").read_text(encoding="utf-8"))
    dur = seconds or spec["duration"]; step = 60 // fps; n = int(round(dur * 60 / step))
    out = Path(out or ROOT / "exports" / "short" / f"{name.replace('/', '_')}.mp4"); out.parent.mkdir(exist_ok=True)
    silent, wav = out.with_suffix(".video.mp4"), out.with_suffix(".wav")
    qa.serve(8797)
    enc = subprocess.Popen([FFMPEG, "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(fps), "-c:v", "mjpeg", "-i", "-",
                            "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p", str(silent)], stdin=subprocess.PIPE)
    t0 = time.time()
    with sync_playwright() as pw:
        b = pw.chromium.launch(); pg = b.new_page(viewport={"width": 405, "height": 720})
        pg.goto(f"http://127.0.0.1:8797/player.html?spec={name}&manual=1"); pg.wait_for_function("Engine.ready || Engine.error")
        if pg.evaluate("Engine.error"): raise SystemExit(pg.evaluate("Engine.error"))
        for i in range(n):
            pg.evaluate(f"Engine.advance({step})")
            enc.stdin.write(base64.b64decode(pg.evaluate("Engine.canvas.toDataURL('image/jpeg', 0.93)").split(",", 1)[1]))
            if i % 300 == 0: print(f"  frame {i}/{n}  ({time.time() - t0:.0f}s)", flush=True)
        enc.stdin.close(); enc.wait()
        pcm = base64.b64decode(pg.evaluate(f"(async () => {{ E = Engine; E.spec.duration = {dur}; return await E.renderAudio(); }})()"))
        b.close()
    with wave.open(str(wav), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(44100); w.writeframes(pcm)
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", str(silent), "-i", str(wav), "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", "-movflags", "+faststart", str(out)], check=True)
    silent.unlink(); wav.unlink()
    print(f"done: {out}  ({out.stat().st_size / 1e6:.1f} MB, {dur}s, {n} frames, {time.time() - t0:.0f}s)")
    return out

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("spec"); ap.add_argument("--fps", type=int, default=60)
    ap.add_argument("--seconds", type=float); ap.add_argument("--out"); a = ap.parse_args()
    render(a.spec, a.fps, a.seconds, a.out)
