"""Add translated titles + descriptions (config/translations.json) to videos in YouTube Studio -> Languages, with the saved upload login.
   python tools/yt_translate.py v1 16            # one video, all four languages (hi, id, vi, fil)
   python tools/yt_translate.py v1 16 --lang hi  # one language only
   python tools/yt_translate.py v1 all           # every video that has a yt_id and an entry in translations.json
It sets the video's original language to English if it is not set yet (leaves 'make this the default for my channel' ticked), then for each language that is
not already in the Translations table: Add language -> fill title/description -> Update -> read the table back. Only translations are added; titles/descriptions in English,
visibility and schedule are never touched. Undo: Studio -> Languages -> the language -> Delete.
Emoji are typed through the page (execCommand), not send_keys, which cannot type emoji."""
import json, os, sys, time
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from chrome_driver import service as chrome_service

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
VER = sys.argv[1] if len(sys.argv) > 1 else "v1"; args = sys.argv[2:]
ONLY_LANG = args[args.index("--lang") + 1] if "--lang" in args else None
WANT = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or args[i - 1] != "--lang")] or ["all"]
NAMES = {"hi": "Hindi", "id": "Indonesian", "vi": "Vietnamese", "fil": "Filipino"}
status = json.loads((ROOT / "config" / f"status.{VER}.json").read_text(encoding="utf-8"))
tr = json.loads((ROOT / "config" / "translations.json").read_text(encoding="utf-8"))
todo = [k for k, v in sorted(status.items()) if (WANT == ["all"] or k in WANT) and v.get("yt_id") and k in tr]
langs = [ONLY_LANG] if ONLY_LANG else list(NAMES)

o = Options(); o.add_argument(f"--user-data-dir={ROOT / 'automation_profile'}"); o.add_argument("--profile-directory=AutomatedUpload")
for a in ("--no-sandbox", "--disable-dev-shm-usage", "--remote-debugging-port=9237", "--window-size=1500,1300"): o.add_argument(a)
o.add_experimental_option("excludeSwitches", ["enable-automation"]); o.add_experimental_option("useAutomationExtension", False)
d = webdriver.Chrome(service=chrome_service(), options=o)
vis = lambda css: [e for e in d.find_elements(By.CSS_SELECTOR, css) if e.is_displayed()]
def btn(text):
    b = [e for e in vis("ytcp-button, button") if e.text.strip() == text]
    if not b: raise RuntimeError(f"button not found: {text}")
    return b[0]
def type_into(el, text):
    d.execute_script("arguments[0].focus(); document.execCommand('selectAll'); document.execCommand('insertText', false, arguments[1]);", el, text)

def open_video(num, v):
    d.get("https://studio.youtube.com"); time.sleep(6)
    d.execute_script("arguments[0].click()", d.find_elements(By.CSS_SELECTOR, 'a[href*="/translations"]')[0]); time.sleep(7)
    for _ in range(5):                                           # the Languages list is paged; our video may be further down
        link = [e for e in d.find_elements(By.CSS_SELECTOR, "a") if v["title"][:30] in e.text]
        if link: break
        nxt = [e for e in vis("#navigate-after, ytcp-icon-button[aria-label='Next page']")]
        if not nxt: break
        d.execute_script("arguments[0].click()", nxt[0]); time.sleep(3)
    if not link: raise RuntimeError("video not found in the Languages list")
    d.execute_script("arguments[0].click()", link[0]); time.sleep(7)
    if "Set language" in d.execute_script("return document.body.innerText"):
        vis("ytcp-text-dropdown-trigger, ytcp-dropdown-trigger")[0].click(); time.sleep(2)
        [e for e in vis("tp-yt-paper-item") if e.text.strip() == "English"][0].click(); time.sleep(1.5); btn("Confirm").click(); time.sleep(5)

def add_language(num, code):
    name = NAMES[code]
    if name in d.execute_script("return document.querySelector('ytcp-table-body, #table, body').innerText.split('Translations')[1] || ''"): return "already there"
    btn("Add language").click(); time.sleep(2)
    [e for e in vis("tp-yt-paper-item") if e.text.strip() == name][0].click(); time.sleep(3)
    boxes = [e for e in vis("div[contenteditable='true'], textarea") if e.size["height"] > 20]
    if len(boxes) < 2: raise RuntimeError(f"expected title + description boxes, found {len(boxes)}")
    type_into(boxes[0], tr[num][code]); type_into(boxes[1], tr["_description"][code]); time.sleep(1.5)
    btn("Update").click(); time.sleep(4)
    for _ in range(12):                                          # Studio can take a while to refresh the table: wait up to ~25 s before calling it missing
        body = d.execute_script("return document.body.innerText")
        if name in body.split("Translations")[-1]: break
        time.sleep(2)
    else: raise RuntimeError("read-back: language row missing after Update")
    return "added"

try:
    for k in todo:
        try:
            open_video(k, status[k])
            for code in langs: print(f"{k} {NAMES[code]}: {add_language(k, code)}", flush=True)
        except Exception as e:
            d.save_screenshot(str(ROOT / "logs" / f"translate_fail_{k}.png")); print(f"{k}: FAILED - {e} (screenshot in logs/)"); break
finally:
    d.quit()
