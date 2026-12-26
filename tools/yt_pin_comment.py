"""Post ONE comment as the channel on a published Short and pin it (a question + a reason to subscribe), using the saved upload login.
   python tools/yt_pin_comment.py v1 02          # one video
   python tools/yt_pin_comment.py v1 all         # every published video that is not pinned yet (scheduled ones are skipped until their time passes)
It posts, pins, then reads the page back ('Pinned by ...' + our text must be there) and only then records `yt_pinned` in config/status.<ver>.json.
Never run twice on the same video: it skips videos already marked pinned. To undo: delete the comment in Studio -> Comments.
Comment text is plain ASCII on purpose (ChromeDriver cannot type emoji)."""
import datetime, json, os, re, sys, time
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from chrome_driver import service as chrome_service

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
VER = sys.argv[1] if len(sys.argv) > 1 else "v1"; WANT = sys.argv[2:] or ["all"]
STATUS = ROOT / "config" / f"status.{VER}.json"
CTA = "New Loop Physics video every day - subscribe so you don't miss the next one. Play them yourself: codeandgravity.me"
Q = {"song": "Which song is this? Drop your guess below. The answer is on codeandgravity.me/guess-the-song.",
     "escape": "Does the ball escape in under 20 seconds? Comment FAST or SLOW before you watch.",
     "swarm": "Will it reach the target in under 30 seconds? Comment YES or NO before you watch.",
     "race": "Which colour escapes first? Comment GREEN, BLUE, PURPLE or PINK before you watch.",
     "split": "How many balls after 10 seconds: under 50 or over 50? Comment UNDER or OVER.",
     "plinko": "Which bin gets the most balls: left, middle or right? Comment your pick.",
     "multiplier": "Guess the final number of balls and comment it before the end.",
     "growth": "Does it fill the shape before bounce 30 or after? Comment BEFORE or AFTER.",
     "speed": "Will the ball get faster than it looks right now? Comment YES or NO, then watch the speed number.",
     "flagrace": "Which flag did you pick? Which two countries should race next?",
     "picture": "How early did you get it? Tell me which flag or picture to do next.",
     "teams": "Which colour did you pick, and did it win?",
     "dominoes": "What shape should the next domino chain have?",
     "pendulum": "Did you expect them to line up again? Comment YES or NO.",
     "basket": "How many did you think would miss?",
     "doors": "Which door did you pick: A, B or C?",
     "marble": "Which colour did you pick, and did it win?",
     "focus": "Did you expect all of them to hit one spot? Comment YES or NO.",
     "sort": "Which sorting method did you pick?",
     "orbit": "Did you expect them to line up again? Comment YES or NO.",
     "breaker": "Attempt 5 or attempt 10: when does it break through? Comment 5 or 10."}

def kind(spec):
    p, ph = spec.get("params", {}), spec["physics"]
    if ph == "rings": return "escape"
    if ph == "swarm": return "race" if p.get("race") else "split" if p.get("split") else "swarm"
    if ph == "breaker": return ph
    if ph == "paint": return "picture"
    if ph != "plinko" and ph != "ray":
        if ph in Q: return ph
        raise SystemExit(f"no pinned question for '{ph}': add one to Q in tools/yt_pin_comment.py")   # never fall through to the song question
    if ph == "plinko": return "multiplier" if "gates" in p else "plinko"
    return "growth" if "growth" in p else "speed" if "accel" in p else "song"

def text_for(num, v):
    spec = json.loads((ROOT / "specs" / f"{v['spec']}.json").read_text(encoding="utf-8"))
    return f"{Q[kind(spec)]} {CTA}"

status = json.loads(STATUS.read_text(encoding="utf-8")); now = datetime.datetime.now()
def live(v): return v.get("yt_id") and v.get("scheduled_at") and datetime.datetime.strptime(v["scheduled_at"], "%Y-%m-%d %H:%M") <= now - datetime.timedelta(minutes=30)
todo = [k for k, v in sorted(status.items()) if (WANT == ["all"] or k in WANT) and live(v) and not v.get("yt_pinned")]
if not todo: raise SystemExit("nothing to do (not live yet, already pinned, or no yt_id)")

o = Options(); o.add_argument(f"--user-data-dir={ROOT / 'automation_profile'}"); o.add_argument("--profile-directory=AutomatedUpload")
for a in ("--no-sandbox", "--disable-dev-shm-usage", "--remote-debugging-port=9230", "--window-size=1400,1200"): o.add_argument(a)
o.add_experimental_option("excludeSwitches", ["enable-automation"]); o.add_experimental_option("useAutomationExtension", False)
d = webdriver.Chrome(service=chrome_service(), options=o)
js_click = lambda el: d.execute_script("arguments[0].click()", el)
def first(css, timeout=15):
    end = time.time() + timeout
    while time.time() < end:
        els = [e for e in d.find_elements(By.CSS_SELECTOR, css) if e.is_displayed()]
        if els: return els[0]
        time.sleep(0.5)
    raise RuntimeError("not found: " + css)

def pin_one(num, v):
    text = text_for(num, v); d.get(f"https://www.youtube.com/watch?v={v['yt_id']}"); time.sleep(6)
    d.execute_script("window.scrollTo(0, 700)"); time.sleep(3)
    for _ in range(6):                                           # comments load lazily
        if d.find_elements(By.CSS_SELECTOR, "ytd-comment-simplebox-renderer"): break
        d.execute_script("window.scrollBy(0, 500)"); time.sleep(1.5)
    mine = lambda: next((t for t in d.find_elements(By.CSS_SELECTOR, "ytd-comment-thread-renderer") if "Loop Physics video every day" in t.text), None)
    if not mine():                                               # post only if our comment is not already there (re-runs never duplicate)
        js_click(first("ytd-comment-simplebox-renderer #placeholder-area")); time.sleep(1)
        box = first("ytd-comment-simplebox-renderer #contenteditable-root"); box.send_keys(text); time.sleep(1)
        js_click(first("ytd-comment-simplebox-renderer #submit-button")); time.sleep(6)
    thread = mine()
    if not thread: raise RuntimeError("posted comment not found in the list")
    d.execute_script("arguments[0].scrollIntoView({block:'center'})", thread); time.sleep(1)
    js_click(thread.find_element(By.CSS_SELECTOR, "#action-menu button, #action-menu yt-icon-button, ytd-menu-renderer button")); time.sleep(1.5)
    items = [e for e in d.find_elements(By.CSS_SELECTOR, "ytd-menu-navigation-item-renderer, ytd-menu-service-item-renderer") if e.is_displayed() and e.text.strip().lower() == "pin"]
    if not items: raise RuntimeError("no 'Pin' item in the comment menu")
    items[0].click(); time.sleep(2)                              # real click: the menu ignores scripted clicks
    dlg = first("yt-confirm-dialog-renderer", 8)
    btns = [e for e in dlg.find_elements(By.CSS_SELECTOR, "#confirm-button button, #confirm-button, button") if e.is_displayed() and e.text.strip().lower() == "pin"] or dlg.find_elements(By.CSS_SELECTOR, "#confirm-button")
    btns[0].click(); time.sleep(4)
    d.get(f"https://www.youtube.com/watch?v={v['yt_id']}"); time.sleep(6); d.execute_script("window.scrollTo(0, 900)"); time.sleep(5)  # read back
    top = d.find_elements(By.CSS_SELECTOR, "ytd-comment-thread-renderer")
    if not top or "Pinned" not in top[0].text or "Loop Physics video every day" not in top[0].text: raise RuntimeError("read-back: top comment is not our pinned comment")
    return text

try:
    for k in todo:
        try:
            text = pin_one(k, status[k]); status[k]["yt_pinned"] = True; STATUS.write_text(json.dumps(status, indent=4, ensure_ascii=False), encoding="utf-8")
            print(f"{k}: pinned and verified -> {text[:70]}...")
        except Exception as e:
            d.save_screenshot(str(ROOT / "logs" / f"pin_fail_{k}.png")); print(f"{k}: FAILED - {e}  (screenshot in logs/)"); break   # stop at the first failure
finally:
    d.quit()
