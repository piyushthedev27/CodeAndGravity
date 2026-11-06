"""Set up the channel's Home tab in Studio -> Customization: Home tab ON, a channel trailer for new visitors, a "Most Watched" playlist section,
a "Loop Physics by format" section with the format playlists, and no more sections of old long videos / all 65 Shorts / all playlists.
   python tools/yt_home_tab.py              # makes the edits, takes screenshots (qa_out/home_*.png), then CANCELS: nothing goes public
   python tools/yt_home_tab.py --publish    # same edits, then Publish
Needs the playlists from tools/yt_playlists.py and the saved upload login (automation_profile/); do not touch the Chrome window.
Undo: Studio -> Customization -> Home tab (change the sections or switch the tab off again)."""
import argparse, json, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ap = argparse.ArgumentParser(); ap.add_argument("--publish", action="store_true"); ap.add_argument("--trailer", default="02", help="number of the video to use as the channel trailer (default 02: most watched, high watch-through)")
a = ap.parse_args()

REMOVE = ["For You", "Videos", "Short videos", "Created playlists"]            # section names in the default layout (empty ones - live, posts, collaborations - stay: visitors never see them)
POPULAR = "Most Watched Loop Physics"
BY_FORMAT = ("Loop Physics by format", ["Ball Escape Challenges (Satisfying Physics)", "Break the Core: Ball vs Spinning Layers", "Guess the Song: Bouncing Ball Music Games",
                                        "Growing & Speeding Ball Physics", "Plinko, Galton Board & Multiplier Balls"])

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from chrome_driver import service as chrome_service
sys.argv = ["youtube_upload.py", "v1"]
import youtube_upload as U

o = Options(); o.add_argument(f"--user-data-dir={U.CHROME_PROFILE_PATH}"); o.add_argument("--profile-directory=AutomatedUpload")
for x in ("--no-sandbox", "--disable-dev-shm-usage", "--remote-debugging-port=9266", "--window-size=1500,1000"): o.add_argument(x)
o.add_experimental_option("excludeSwitches", ["enable-automation"]); o.add_experimental_option("useAutomationExtension", False)
d = webdriver.Chrome(service=chrome_service(), options=o)
(ROOT / "qa_out").mkdir(exist_ok=True)
shot = lambda n: d.save_screenshot(str(ROOT / "qa_out" / f"home_{n}.png"))
js_click = lambda el: d.execute_script("arguments[0].click()", el)
click = lambda el: ActionChains(d).move_to_element(el).click().perform()

def wait(fn, timeout=30, every=1.0):
    end = time.time() + timeout
    while time.time() < end:
        r = fn()
        if r: return r
        time.sleep(every)
    return None
def visible(css): return [e for e in d.find_elements(By.CSS_SELECTOR, css) if e.is_displayed()]
def item(text): return next((e for e in visible("tp-yt-paper-item") if e.text.strip() == text), None)
def dialog(): return next((e for e in visible("ytcp-dialog, tp-yt-paper-dialog") if e.text.strip()), None)
def section_titles(): return [s.text.split("\n")[0] for s in d.find_elements(By.CSS_SELECTOR, "ytcp-shelf-predefined-v2, ytcp-shelf-list-item")]

def add_section(kind):
    btn = next(e for e in d.find_elements(By.XPATH, "//*[normalize-space(text())='Add section']") if e.is_displayed()); js_click(btn)
    it = wait(lambda: item(kind), 10)
    if not it: shot("nomenu"); raise RuntimeError(f"no '{kind}' in the Add section menu")
    js_click(it); time.sleep(3)

def remove_section(name):
    shelf = next((e for e in d.find_elements(By.CSS_SELECTOR, "ytcp-shelf-predefined-v2") if e.text.startswith(name + " (") or e.text.split("\n")[0] == name), None)
    opt = shelf.find_element(By.CSS_SELECTOR, f"[aria-label='{name} options']") if shelf else None
    if not opt: print(f"  section '{name}': not there"); return
    click(opt); time.sleep(1.5)
    it = next((e for e in visible("tp-yt-paper-item") if "remove" in e.text.lower() or "delete" in e.text.lower()), None)
    if not it: shot("noremove"); raise RuntimeError("no remove entry in the options menu of " + name + ": " + str([e.text for e in visible("tp-yt-paper-item")]))
    js_click(it); time.sleep(2)
    dlg = dialog()
    if dlg:                                                                  # some versions ask to confirm
        btn = next((e for e in dlg.find_elements(By.CSS_SELECTOR, "ytcp-button") if e.is_displayed() and e.text.strip() in ("Delete", "Remove")), None)
        if btn: js_click(btn); time.sleep(2)
    print(f"  removed section: {name}")

try:
    d.get("https://studio.youtube.com/"); time.sleep(6)
    cid = d.current_url.split("/channel/")[1].split("/")[0]
    d.get(f"https://studio.youtube.com/channel/{cid}/editing/sections"); time.sleep(10)
    tab = next(e for e in d.find_elements(By.CSS_SELECTOR, "tp-yt-paper-tab") if e.text.strip() == "Home tab"); js_click(tab); time.sleep(5)
    sw = next(b for b in d.find_elements(By.CSS_SELECTOR, "ytcp-home-tab-section button"))
    label = sw.get_attribute("aria-label") or ""
    print("home tab switch:", label)
    if label.lower().startswith("show"): d.execute_script("document.elementFromPoint(arguments[0], arguments[1]).click()", 1120, 250); time.sleep(3)
    print("sections before:", section_titles()[::2])
    for name in REMOVE: remove_section(name)

    ttl = json.loads((ROOT / "config" / "status.v1.json").read_text(encoding="utf-8"))[a.trailer]["title"]
    add_section("Channel trailer")
    dlg = dialog(); box = dlg.find_element(By.CSS_SELECTOR, "input")
    key = ttl[:next((i for i, c in enumerate(ttl) if ord(c) > 127), len(ttl))]        # up to the emoji (ChromeDriver cannot type emoji); the trailing space tells "Balls " from "Balls,"
    box.send_keys(key); time.sleep(3)
    cards = [e for e in dlg.find_elements(By.CSS_SELECTOR, "ytcp-entity-card, ytcp-video-card, [role='button']") if e.is_displayed() and e.text.strip() and key in e.text]
    if len(cards) != 1: shot("trailer_none"); raise RuntimeError(f"{len(cards)} videos match the title of video {a.trailer} (need exactly 1)")
    js_click(cards[0]); time.sleep(3); shot("trailer")
    seen = d.execute_script("var e = document.querySelector('ytcp-channel-editing-sections-tab'); return e ? e.innerText : ''")
    if key not in seen: raise RuntimeError("the trailer section does not show the chosen video")
    if dialog(): print("  trailer dialog still open:", dialog().text[:120].replace("\n", " | "))
    else: print("  trailer chosen:", a.trailer)

    add_section("Single playlist")
    dlg = dialog(); rows_ = [e for e in dlg.find_elements(By.CSS_SELECTOR, "ytcp-entity-card, [role='button']") if e.is_displayed() and e.text.strip().startswith(POPULAR)]
    if len(rows_) != 1: shot("pl_none"); raise RuntimeError(f"{len(rows_)} cards match the playlist {POPULAR} (need exactly 1)")
    js_click(rows_[0]); time.sleep(3); shot("popular")
    if dialog(): print("  single-playlist dialog still open:", dialog().text[:120].replace("\n", " | "))

    add_section("Multiple playlists")
    dlg = dialog(); title, names = BY_FORMAT
    tbox = next(e for e in dlg.find_elements(By.CSS_SELECTOR, "input") if e.is_displayed() and e.is_enabled()); tbox.send_keys(title); time.sleep(1)
    row_text = "var a = arguments[0]; while (a.parentElement && a.parentElement.querySelectorAll('ytcp-checkbox-lit').length === 1) a = a.parentElement; return a.innerText"
    for n in names:
        cbs = [e for e in dlg.find_elements(By.CSS_SELECTOR, "ytcp-checkbox-lit") if n in d.execute_script(row_text, e)]
        if len(cbs) != 1: shot("pl_none2"); raise RuntimeError(f"{len(cbs)} playlist rows match {n} (need exactly 1)")
        js_click(cbs[0]); time.sleep(0.7)
    shot("byformat")
    done = next(e for e in dlg.find_elements(By.CSS_SELECTOR, "ytcp-button") if e.text.strip() == "Done"); js_click(done); time.sleep(3)
    print("sections after:", section_titles()[::2]); shot("layout")
    if a.publish:
        pub = next(e for e in d.find_elements(By.CSS_SELECTOR, "ytcp-button") if e.is_displayed() and e.text.strip() == "Publish"); js_click(pub); time.sleep(6); shot("published")
        print("published")
    else:
        cancel = next(e for e in d.find_elements(By.CSS_SELECTOR, "ytcp-button") if e.is_displayed() and e.text.strip() == "Cancel"); js_click(cancel); time.sleep(2)
        print("dry run: nothing published (Cancel clicked). Look at qa_out/home_layout.png, then run with --publish")
finally:
    d.quit()
