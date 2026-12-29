"""Put the channel's Shorts into playlists (one per format) using Studio's bulk "Add to playlist", then read the public playlists back.
   python tools/yt_playlists.py --dry                 # show which videos go where, touch nothing
   python tools/yt_playlists.py                       # create missing playlists (Public) and add every video
   python tools/yt_playlists.py --only song early     # only these groups
   python tools/yt_playlists.py --delete song         # delete that group's playlist (permanent; the videos stay), e.g. to rebuild a wrong one
Groups: escape, song, breaker, growth, plinko (from each spec's physics), popular (the 8 most viewed numbered videos in the latest snapshot of config/analytics_log.json) and early (every Short on the channel that is not one of our numbered videos).
Only videos that are missing from the public playlist are added (Studio itself WOULD add a second copy). Needs the saved upload login (automation_profile/); do not touch the Chrome window.
Undo: Studio -> Content -> Playlists -> delete the playlist (the videos stay)."""
import argparse, json, re, shutil, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ap = argparse.ArgumentParser(); ap.add_argument("--dry", action="store_true"); ap.add_argument("--only", nargs="*"); ap.add_argument("--ver", default="v1"); ap.add_argument("--delete", nargs="*", help="delete these groups' playlists (only the playlists this tool manages; videos stay)")
a = ap.parse_args()
status = json.loads((ROOT / "config" / f"status.{a.ver}.json").read_text(encoding="utf-8"))

GROUPS = {
    "escape": ("Ball Escape Challenges (Satisfying Physics)", "Satisfying ball escape simulations: can the ball break out of the rings, and how many balls will there be?"),
    "song": ("Guess the Song: Bouncing Ball Music Games", "Guess the song from a bouncing ball: every bounce plays one note of a famous melody."),
    "breaker": ("Break the Core: Ball vs Spinning Layers", "Ball physics simulations where the ball is launched faster every attempt to break spinning layers and reach the core."),
    "growth": ("Growing & Speeding Ball Physics", "Bouncing ball physics where the ball grows bigger or faster with every bounce."),
    "plinko": ("Plinko, Galton Board & Multiplier Balls", "Plinko and Galton board simulations that build a bell curve, and gates that multiply the balls."),
    "popular": ("Most Watched Loop Physics", "The most watched ball physics loops on the channel: ball escapes, balls that multiply, breaking the core and guess-the-song games."),
    "early": ("Early Experiments", "The first physics and geometry experiments from the channel, before the Loop Physics series."),
    "picture": ("Guess the Flag & Picture: Bouncing Balls", "Guess the flag or picture while bouncing balls reveal it one square at a time."),
    "battle": ("Colour Battle Simulations: Which Team Wins?", "Colour battle simulations: balls convert each other until one team owns every ball."),
    "chain": ("Dominoes & Chain Reaction Simulations", "Domino spirals and splitting balls: one small push starts a satisfying chain reaction."),
    "country": ("Flag Races: Which Country Wins?", "Pick your country. Two flags fill square by square and the first full flag wins. Races and full tournaments."),
    "race": ("Pick a Winner: Marble & Sorting Races", "Pick a marble colour, a door or a sorting method, then watch which one wins."),
    "waves": ("Pendulum Waves & Satisfying Maths", "Pendulum waves, a curved mirror and basketball shots: satisfying physics calculated in code."),
}

BY_PHYSICS = {"rings": "escape", "swarm": "escape", "breaker": "breaker", "plinko": "plinko", "paint": "picture", "teams": "battle", "flagrace": "country", "split": "chain",
              "dominoes": "chain", "pendulum": "waves", "focus": "waves", "basket": "waves", "orbit": "waves", "sort": "race", "doors": "race", "marble": "race"}
def group_of(spec):
    ph, p = spec["physics"], spec.get("params", {})
    if ph != "ray": return BY_PHYSICS[ph]                       # unknown type: stop (KeyError) rather than file it in the wrong playlist
    return "growth" if ("growth" in p or "accel" in p) else "song"

ours, targets = set(), {k: [] for k in GROUPS}
for num, v in sorted(status.items()):
    ours.add(v.get("old_yt_id"))                                # replaced uploads (Private) must not land in any playlist
    if not v.get("yt_id"): continue
    if (v.get("scheduled_at") or "") > time.strftime("%Y-%m-%d %H:%M"): ours.add(v["yt_id"]); continue    # not public yet: it cannot be seen in the public list, so it could be added twice
    ours.add(v["yt_id"]); spec = json.loads((ROOT / "specs" / f"{v['spec']}.json").read_text(encoding="utf-8"))
    targets[group_of(spec)].append((num, v["yt_id"]))
snap = json.loads((ROOT / "config" / "analytics_log.json").read_text(encoding="utf-8"))["snapshots"][-1]["videos"]
top = sorted((n for n in snap if status.get(n, {}).get("yt_id")), key=lambda n: -snap[n].get("views", 0))[:8]
targets["popular"] = [(n, status[n]["yt_id"]) for n in top]
want = a.delete or a.only or list(GROUPS)
# Studio's bulk "Add to playlist" adds a video AGAIN if it is already there (found 2026-12-29: up to 3 copies), so read the public playlists first and only add what is missing
def public_ids():
    yt = shutil.which("yt-dlp")
    if not yt: raise SystemExit("yt-dlp is needed to see what is already in the playlists (pip install yt-dlp); without it this tool would add duplicates")
    ls = lambda u: [json.loads(l) for l in subprocess.run([yt, "--flat-playlist", "-j", u], capture_output=True, text=True, encoding="utf-8").stdout.splitlines()]
    pls = ls("https://www.youtube.com/@codeandgravity/playlists")
    if not pls: raise SystemExit("could not read the public playlists: stop, or videos would be added twice")
    return {p["title"]: [v["id"] for v in ls(p["url"])] for p in pls}
if not a.delete:
    have = public_ids(); done = {k: set(have.get(GROUPS[k][0], [])) for k in GROUPS}
    for k in want:
        ids = have.get(GROUPS[k][0], []); twice = len(ids) - len(set(ids))
        if twice: print(f"!! {GROUPS[k][0]}: {twice} duplicate entries. Rebuild it: --delete {k}, then --only {k}")
    targets = {k: [(n, i) for n, i in v if i not in done[k]] for k, v in targets.items()}
else: done = {k: set() for k in GROUPS}
for k in want: print(f"{k:8} {GROUPS[k][0]}: {[n for n, _ in targets[k]] if k != 'early' else 'all other Shorts on the channel'}")
if a.dry: raise SystemExit

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from chrome_driver import service as chrome_service
sys.argv = ["youtube_upload.py", a.ver]
import youtube_upload as U

o = Options(); o.add_argument(f"--user-data-dir={U.CHROME_PROFILE_PATH}"); o.add_argument("--profile-directory=AutomatedUpload")
for x in ("--no-sandbox", "--disable-dev-shm-usage", "--remote-debugging-port=9264", "--window-size=1500,1000"): o.add_argument(x)
o.add_experimental_option("excludeSwitches", ["enable-automation"]); o.add_experimental_option("useAutomationExtension", False)
d = webdriver.Chrome(service=chrome_service(), options=o)
(ROOT / "qa_out").mkdir(exist_ok=True)
shot = lambda n: d.save_screenshot(str(ROOT / "qa_out" / f"playlists_{n}.png"))
click = lambda el: ActionChains(d).move_to_element(el).click().perform()
js_click = lambda el: d.execute_script("arguments[0].click()", el)

def wait(fn, timeout=30, every=1.0):
    end = time.time() + timeout
    while time.time() < end:
        r = fn()
        if r: return r
        time.sleep(every)
    return None

def rows():
    return d.find_elements(By.CSS_SELECTOR, "ytcp-video-row")
def row_id(r):
    return r.find_element(By.CSS_SELECTOR, "a#video-title").get_attribute("href").split("/video/")[1].split("/")[0]
def visible(css):
    return [e for e in d.find_elements(By.CSS_SELECTOR, css) if e.is_displayed()]
def dialog():
    return next(iter(visible("ytcp-playlist-dialog")), None)

def open_dialog():
    for attempt in range(3):                               # right after a Save the first click can be swallowed
        btn = [e for e in d.find_elements(By.XPATH, "//ytcp-bulk-add-playlists//*[contains(normalize-space(.), 'Add to playlist')]") if e.is_displayed()]
        click(btn[-1]) if attempt == 0 else js_click(btn[-1])
        if wait(dialog, 10): break
        shot("nodialog"); time.sleep(5)
    else: raise RuntimeError("playlist dialog did not open")
    time.sleep(1)

def entries():
    """{title: checkbox element} of the playlists listed in the open dialog"""
    out = {}
    for cb in dialog().find_elements(By.CSS_SELECTOR, "ytcp-checkbox-lit"):
        t = d.execute_script("return (arguments[0].closest('label')||arguments[0].parentElement).innerText", cb).strip()
        if t: out[t] = cb
    return out
def is_checked(cb):
    return d.execute_script("return arguments[0].hasAttribute('checked') || arguments[0].getAttribute('aria-checked') === 'true'", cb)

def create_playlist(title, desc):
    dlg = dialog()
    btn = [e for e in dlg.find_elements(By.XPATH, ".//*[normalize-space(text())='New playlist' or normalize-space(text())='Create playlist']") if e.is_displayed()]
    click(btn[0]); time.sleep(1.5)
    item = [e for e in d.find_elements(By.XPATH, "//tp-yt-paper-item | //ytcp-text-menu//yt-formatted-string") if e.is_displayed() and e.text.strip() == "New playlist"]
    if item: click(item[0]); time.sleep(2)
    form = [e for e in d.find_elements(By.CSS_SELECTOR, "[contenteditable='true'], textarea") if e.is_displayed()]
    U.set_text_js(d, form[0], title); U.set_text_js(d, form[1], desc); time.sleep(1)
    vis = d.execute_script("return [...document.querySelectorAll('ytcp-dropdown-trigger')].filter(e=>e.offsetParent).map(e=>e.innerText.replace(/\\n/g,' ')).join(' / ')")
    if "Public" not in vis: raise RuntimeError(f"new playlist is not Public: {vis}")
    create = next(e for e in d.find_elements(By.XPATH, "//ytcp-button[normalize-space(.)='Create']") if e.is_displayed()
                  and d.execute_script("var m = arguments[0].closest('ytcp-dialog, tp-yt-paper-dialog'); return !!m && m.innerText.includes('Create a new playlist')", e))    # not the Create button in the top bar
    if not wait(lambda: create.get_attribute("aria-disabled") != "true", 15): shot("create_disabled"); raise RuntimeError("Create button stayed disabled")
    click(create)
    if not wait(lambda: not any("Create a new playlist" in e.text for e in visible("ytcp-dialog, tp-yt-paper-dialog")), 20):    # the form must close, otherwise nothing was created
        shot("create_failed"); raise RuntimeError("the create-playlist form did not close")
    time.sleep(2)
    print(f"  created playlist: {title}")

def selected_count():
    t = next(iter(visible("ytcp-bulk-actions")), None)
    m = re.search(r"(\d+) selected", t.text) if t else None
    return int(m.group(1)) if m else 0
def clear_selection():
    """Studio clears the selection itself after Save; if anything is still ticked, untick it (never tick)"""
    time.sleep(1.5)
    for r in rows():
        cb = r.find_element(By.CSS_SELECTOR, "ytcp-checkbox-lit")
        if is_checked(cb): js_click(cb)
    time.sleep(1)
    if selected_count(): raise RuntimeError("could not clear the selection")

def add_to(group, ids_here, picked_rows):
    title, desc = GROUPS[group]
    if selected_count() != len(ids_here): shot("selection"); raise RuntimeError(f"{selected_count()} selected but {len(ids_here)} intended for {title}: NOT saving")
    open_dialog()
    ent = entries()
    if title not in ent:
        create_playlist(title, desc); ent = entries()
    if title not in ent: shot("nocreate"); raise RuntimeError("playlist not found after creating: " + title)
    cb = ent[title]
    if not is_checked(cb): click(cb); time.sleep(1)
    if not is_checked(ent[title]): shot("notchecked"); raise RuntimeError("could not tick " + title)
    save = next(e for e in dialog().find_elements(By.XPATH, ".//ytcp-button[normalize-space(.)='Save']") if e.is_displayed())
    if save.get_attribute("aria-disabled") == "true":                       # nothing to change: every selected video is already in the playlist
        ActionChains(d).send_keys(Keys.ESCAPE).perform(); time.sleep(1.5)
        if dialog(): shot("stillopen"); raise RuntimeError("could not close the dialog")
        clear_selection(); print(f"  {title}: already complete ({len(ids_here)} video(s) on this page)"); return
    click(save); time.sleep(4)
    if dialog(): shot("stillopen"); raise RuntimeError("dialog still open after Save")
    clear_selection()
    print(f"  {title}: added {len(ids_here)} video(s)")

def delete_playlist(key):
    title = GROUPS[key][0]
    tab = next(e for e in d.find_elements(By.CSS_SELECTOR, "tp-yt-paper-tab") if e.text.strip() == "Playlists"); js_click(tab)
    prow = wait(lambda: next((r for r in d.find_elements(By.CSS_SELECTOR, "ytcp-playlist-row") if title in r.text), None), 20)
    if not prow: print(f"  {title}: no such playlist, nothing to delete"); return
    d.get(prow.find_element(By.CSS_SELECTOR, "a").get_attribute("href")); time.sleep(8)
    opt = next(e for e in d.find_elements(By.CSS_SELECTOR, "ytcp-icon-button") if e.is_displayed() and e.get_attribute("aria-label") == "Options"); click(opt); time.sleep(1.5)
    click(next(e for e in d.find_elements(By.CSS_SELECTOR, "tp-yt-paper-item") if e.is_displayed() and e.text.strip() == "Delete")); time.sleep(2)
    dlg = next(e for e in visible("ytcp-dialog, tp-yt-paper-dialog") if "permanent" in e.text)
    if f'Delete "{title}"?' not in dlg.text: shot("delete_title"); raise RuntimeError("the confirm dialog names a different playlist: NOT deleting")
    click(next(e for e in dlg.find_elements(By.XPATH, ".//ytcp-button[normalize-space(.)='Delete']") if e.is_displayed())); time.sleep(4)
    print(f"  deleted playlist: {title}")

try:
    d.get("https://studio.youtube.com/"); time.sleep(6)
    cid = d.current_url.split("/channel/")[1].split("/")[0]
    if a.delete:
        d.get(f"https://studio.youtube.com/channel/{cid}/videos/short"); wait(rows, 45)
        for k in a.delete: delete_playlist(k)
        raise SystemExit                                  # the finally below closes Chrome
    d.get(f"https://studio.youtube.com/channel/{cid}/videos/short")
    if not wait(rows, 45): shot("norows"); raise RuntimeError("Studio shows no videos (page error?) - try again")
    page = 1
    while True:
        rs = rows(); ids = {row_id(r): r for r in rs}
        print(f"page {page}: {len(rs)} rows")
        for g in want:
            ids_g = {i for _, i in targets[g]} if g != "early" else {i for i in ids if i not in ours and i not in done["early"]}
            here = [ids[i] for i in ids if i in ids_g]
            if not here: continue
            clear_selection()
            for r in here: js_click(r.find_element(By.CSS_SELECTOR, "ytcp-checkbox-lit"))
            time.sleep(1)
            add_to(g, [i for i in ids if i in ids_g], here)
        nxt = [e for e in d.find_elements(By.CSS_SELECTOR, "ytcp-table-footer #navigate-after, #navigate-after") if e.is_displayed() and e.get_attribute("aria-disabled") != "true"]
        if not nxt: break
        first = row_id(rs[0]); js_click(nxt[0]); page += 1
        if not wait(lambda: rows() and row_id(rows()[0]) != first, 30): break      # wait for the NEXT page, not the old rows still in the DOM
        time.sleep(2)
finally:
    d.quit()

# read back what is public now (needs yt-dlp on PATH; otherwise check Studio -> Content -> Playlists)
print("read-back (public playlists):")
yt = shutil.which("yt-dlp")
if not yt: print("  yt-dlp not found: check the counts in Studio -> Content -> Playlists")
else:
    r = subprocess.run([yt, "--flat-playlist", "-j", f"https://www.youtube.com/channel/{cid}/playlists"], capture_output=True, text=True, encoding="utf-8")
    for l in r.stdout.splitlines():
        p = json.loads(l); n = len(subprocess.run([yt, "--flat-playlist", "-j", p["url"]], capture_output=True, text=True, encoding="utf-8").stdout.splitlines())
        print(f"  {p['title']}: {n} public video(s)")
