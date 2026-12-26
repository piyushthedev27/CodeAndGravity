"""Audio-only preview of every arrangement on one spec (no video): python tools/music_demo.py v1/95_short_dominoes
   writes exports/music_demo_<style>.wav and prints mean/peak dB. Listen to pick a style per video."""
import base64, json, subprocess, sys, wave, re
from pathlib import Path
import imageio_ffmpeg
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).parent)); import qa
ROOT = Path(__file__).resolve().parent.parent; FF = imageio_ffmpeg.get_ffmpeg_exe()
name = sys.argv[1] if len(sys.argv) > 1 else "v1/95_short_dominoes"
styles = sys.argv[2:] or ["pad", "music-box", "keys", "ambient", "guitar", "pulse", "strings"]
qa.serve(8797)
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={"width": 405, "height": 720})
    for st in styles:
        pg.goto(f"http://127.0.0.1:8797/player.html?spec={name}&manual=1"); pg.wait_for_function("Engine.ready || Engine.error")
        n = int(json.loads((ROOT / "specs" / f"{name}.json").read_text(encoding="utf-8"))["duration"] * 60)
        pg.evaluate(f"for (let i=0;i<{n};i++) Engine.advance(1); Engine.spec.music.style = {json.dumps(None if st == 'pad' else st)};")
        pcm = base64.b64decode(pg.evaluate("(async () => await Engine.renderAudio())()"))
        out = ROOT / "exports" / f"music_demo_{st}.wav"
        with wave.open(str(out), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(44100); w.writeframes(pcm)
        r = subprocess.run([FF, "-i", str(out), "-af", "loudnorm=I=-16:TP=-1.5:print_format=summary,volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
        print(st, re.findall(r"(mean_volume|max_volume): (-?[\d.]+)", r))
    b.close()
