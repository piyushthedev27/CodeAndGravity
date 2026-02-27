"""
record_playwright.py - Automated Physics - Playwright Recorder (Final)

Recording strategy (zero lag, perfect audio sync):
  1. DPR forced to 1 via init-script -> canvas stays at 1080x1920 (not 2160x3840)
     This reduces encoding work by 4x and eliminates the startup lag.
  2. Page loads WITHOUT ?record=true -> simulation warms up freely for 3 seconds.
  3. Audio pre-started 1.5 s before recording so the 1s fade-in completes
     before the MediaRecorder's first frame - no audible "silence at start".
  4. Recording triggered via #btn-record click for exactly 60 seconds.
  5. forceStopRecording() fires -> onstop -> blob -> a.click() -> download captured.
  6. File saved to exports/v1.2/ and status.v1.2.json updated.

Requirements  (.venv):
    pip install playwright
    playwright install chromium        <- first time only
"""

import asyncio
import datetime
import http.server
import json
import os
import signal
import socketserver
import threading
import sys
import codecs
from pathlib import Path

# Force UTF-8 encoding for Windows terminals
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
        sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')
    except Exception:
        pass

from playwright.async_api import async_playwright

# ------------------------------------------------------------------------------
#  CONFIG
# ------------------------------------------------------------------------------
PROJECT_DIR  = Path(__file__).parent.resolve()
EXPORTS_DIR  = PROJECT_DIR / "exports" / "v1.2"
STATUS_FILE  = PROJECT_DIR / "status.v1.2.json"
SERVER_PORT  = 8767          # separate port to avoid conflicts
BASE_URL     = f"http://localhost:{SERVER_PORT}"
REC_DURATION = 60            # seconds per video
WARMUP_SECS  = 3             # simulation warmup
AUDIO_PRE    = 1.5           # audio pre-warm (covers fade-in)
DL_TIMEOUT   = 300_000       # 5-min timeout

EXPORTS_DIR.mkdir(parents=True, exist_ok=True)

SIMULATIONS = [
    {"num": "01", "file": "simulations/v2/01_ball_shrinking_circle_v2.html", "title": "Brutalist Chrome Ball"},
    {"num": "02", "file": "simulations/v2/02_ball_multiplying_v2.html",      "title": "Retro CRT Pixel Ball"},
    {"num": "03", "file": "simulations/v2/03_layered_walls_v2.html",         "title": "Molten Iron Ball"},
    {"num": "04", "file": "simulations/v2/04_spinning_hexagon_v2.html",      "title": "Holographic Prism Ball"},
    {"num": "05", "file": "simulations/v2/05_galton_board_v2.html",          "title": "Blueprint Probability"},
    {"num": "06", "file": "simulations/v2/06_neon_vortex_v2.html",           "title": "Bioluminescent Jelly"},
    {"num": "07", "file": "simulations/v2/07_spring_galaxy_v2.html",         "title": "Plasma Starfield"},
    {"num": "08", "file": "simulations/v2/08_rainbow_cascade_v2.html",       "title": "Watercolor Wash"},
    {"num": "09", "file": "simulations/v2/09_bouncing_ball_song_v2.html",    "title": "Vinyl Record Song"},
    {"num": "10", "file": "simulations/v2/10_double_pendulum_v2.html",       "title": "Ink Splatter Chaos"},
    {"num": "11", "file": "simulations/v2/11_fluid_simulation_v2.html",      "title": "Lava Lamp Fluid"},
    {"num": "12", "file": "simulations/v2/12_polygon_collisions_v2.html",    "title": "Origami Paper Matrix"},
    {"num": "13", "file": "simulations/v2/13_marble_race_v2.html",           "title": "Industrial Copper Race"},
    {"num": "14", "file": "simulations/v2/14_wrecking_ball_v2.html",         "title": "Stone Temple Wrecking Ball"},
    {"num": "15", "file": "simulations/v2/15_color_mixing_v2.html",          "title": "Neon Liquid Mixer"},
]

# ------------------------------------------------------------------------------
#  STATUS.JSON HELPERS
# ------------------------------------------------------------------------------
def load_status() -> dict:
    if STATUS_FILE.exists():
        with open(STATUS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    data = {}
    for s in SIMULATIONS:
        data[s["num"]] = {
            "title": s["title"], "recorded": False, "uploaded": False,
            "file": "", "date": "", "export_path": str(EXPORTS_DIR) + "\\",
            "recorded_at": "", "uploaded_at": ""
        }
    save_status(data)
    return data

def save_status(data: dict):
    with open(STATUS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def mark_recorded(data: dict, num: str, filename: str, path: str):
    now = datetime.datetime.now()
    data[num].update({
        "recorded":    True,
        "file":        filename,
        "export_path": path,
        "date":        now.strftime("%Y-%m-%d"),
        "recorded_at": now.strftime("%Y-%m-%d %H:%M:%S"),
    })
    save_status(data)
    print(f"  [JSON] {num} -> recorded OK | {filename}")

def mark_failed(data: dict, num: str):
    data[num].update({
        "recorded": False,
        "failed":   True,
        "date":     datetime.datetime.now().strftime("%Y-%m-%d"),
    })
    save_status(data)
    print(f"  [JSON] {num} -> FAILED")

# ------------------------------------------------------------------------------
#  LOCAL HTTP SERVER
# ------------------------------------------------------------------------------
def _start_server():
    os.chdir(PROJECT_DIR)
    class _Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    try:
        with socketserver.TCPServer(("", SERVER_PORT), _Q) as h:
            print(f"[Server] http://localhost:{SERVER_PORT}")
            h.serve_forever()
    except Exception as e:
        print(f"[Server Error] {e}")

threading.Thread(target=_start_server, daemon=True).start()
import time; time.sleep(3)

# ------------------------------------------------------------------------------
#  SIGNAL HANDLER
# ------------------------------------------------------------------------------
_stop = False
def _on_sigint(sig, frame):
    global _stop
    print("\n  [!] Ctrl+C - stopping after current sim.")
    _stop = True
signal.signal(signal.SIGINT, _on_sigint)

# ------------------------------------------------------------------------------
#  RECORD ONE SIMULATION
# ------------------------------------------------------------------------------
async def record_one(page, sim: dict, status: dict) -> bool:
    num  = sim["num"]
    stem = sim["file"].split("/")[-1].replace(".html", "")
    url  = f"{BASE_URL}/{sim['file']}?rotate=true"

    print(f"\n{'='*58}")
    print(f"  [{num}/15]  {sim['title']}")
    print(f"{'='*58}")

    def _on_console(msg):
        txt = msg.text
        if any(t in txt for t in ("[Recorder]", "[WC]", "[SimComplete]")):
            print(f"  [Browser] {txt.encode('ascii','replace').decode()}")
    page.on("console", _on_console)

    try:
        async with page.expect_download(timeout=DL_TIMEOUT) as dl_info:
            await page.goto(url, wait_until="domcontentloaded", timeout=20_000)
            await page.wait_for_selector("#btn-record", timeout=15_000)
            print("  [OK] Page loaded")

            print(f"  [WARMUP] {WARMUP_SECS}s...")
            await asyncio.sleep(WARMUP_SECS)

            await page.evaluate("window.startAmbient ? window.startAmbient() : null")
            print(f"  [AUDIO] Pre-warming {AUDIO_PRE}s...")
            await asyncio.sleep(AUDIO_PRE)

            print(f"  [REC] Starting {REC_DURATION}s...")
            await page.click("#btn-record")
            await asyncio.sleep(REC_DURATION)

            print("  [STOP] Stopping recorder...")
            await page.evaluate("if(window.forceStopRecording) window.forceStopRecording()")
            await asyncio.sleep(6)

        download = await dl_info.value
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        final_name = f"{stem}_{ts}.webm"
        final_path = EXPORTS_DIR / final_name

        await download.save_as(str(final_path))
        mb = final_path.stat().st_size / 1e6
        print(f"  [OK] Saved -> exports/v1.2/{final_name} ({mb:.1f} MB)")

        mark_recorded(status, num, final_name, str(final_path))
        page.remove_listener("console", _on_console)
        return True

    except Exception as e:
        print(f"  [ERR] {str(e).encode('ascii','replace').decode()}")
        try:
            await page.evaluate("if(window.forceStopRecording) window.forceStopRecording()")
        except Exception:
            pass
        mark_failed(status, num)
        page.remove_listener("console", _on_console)
        return False

# ------------------------------------------------------------------------------
#  MAIN
# ------------------------------------------------------------------------------
async def main_async():
    print("------------------------------------------------------------")
    print("   AUTOMATED PHYSICS - Playwright Recorder (Final)")
    print(f"   {REC_DURATION}s per video - exports/v1.2/ - status.v1.2.json")
    print("------------------------------------------------------------\n")

    status = load_status()
    pending = [s for s in SIMULATIONS if not status.get(s["num"], {}).get("recorded")]
    done    = len(SIMULATIONS) - len(pending)
    print(f"  {done} already recorded - {len(pending)} remaining\n")

    async with async_playwright() as pw:
        browser = await pw.chromium.launch(
            headless=True,
            args=[
                "--no-sandbox",
                "--disable-dev-shm-usage",
                "--autoplay-policy=no-user-gesture-required",
                "--use-fake-ui-for-media-stream",
                "--use-fake-device-for-media-stream",
                "--enable-gpu",
                "--enable-gpu-rasterization",
                "--enable-zero-copy",
                "--ignore-gpu-blocklist",
                "--enable-accelerated-2d-canvas",
                "--disable-background-timer-throttling",
                "--disable-renderer-backgrounding",
                "--disable-backgrounding-occluded-windows",
                "--disable-features=CalculateNativeWinOcclusion",
                "--allow-running-insecure-content",
                "--disable-web-security",
            ]
        )

        context = await browser.new_context(
            viewport={"width": 1080, "height": 1920},
            accept_downloads=True,
        )

        await context.add_init_script(
            "Object.defineProperty(window, 'devicePixelRatio', { get: () => 1 });"
        )

        page = await context.new_page()

        for sim in SIMULATIONS:
            if _stop:
                print("  [!] Stop requested.")
                break

            num = sim["num"]
            if status.get(num, {}).get("recorded"):
                print(f"  [SKIP] {num} - {sim['title']}")
                continue

            ok = await record_one(page, sim, status)
            if not ok:
                print(f"  [ERR] Sim {num} failed.")

            await asyncio.sleep(2)

        await browser.close()

    print("\n  [DONE] All simulations processed.")


def main():
    asyncio.run(main_async())


if __name__ == "__main__":
    main()
