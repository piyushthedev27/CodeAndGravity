"""Set the YouTube channel description from assets/youtube_channel_description.txt (Studio -> Customization -> Profile), with the saved upload login, then reload and read it back.
   python tools/yt_channel_description.py --dry    # types it, screenshots, does NOT press Publish
   python tools/yt_channel_description.py          # types it, presses Publish, reloads, checks the text is there
Only the description changes (banner, picture, links are not touched). Undo: put the old text back in Studio. Max 1000 characters."""
import sys, time
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from chrome_driver import service

ROOT = Path(__file__).resolve().parent.parent; (ROOT / "logs").mkdir(exist_ok=True)
DRY = "--dry" in sys.argv; text = (ROOT / "assets" / "youtube_channel_description.txt").read_text(encoding="utf-8").strip()
if len(text) > 1000: raise SystemExit(f"description is {len(text)} characters, max 1000")
o = Options(); o.add_argument(f"--user-data-dir={ROOT / 'automation_profile'}"); o.add_argument("--profile-directory=AutomatedUpload")
for a in ("--no-sandbox", "--disable-dev-shm-usage", "--remote-debugging-port=9266", "--window-size=1500,1500"): o.add_argument(a)
o.add_experimental_option("excludeSwitches", ["enable-automation"]); o.add_experimental_option("useAutomationExtension", False)
d = webdriver.Chrome(service=service(), options=o)
URL = "https://studio.youtube.com/channel/UCBdYaXe_y7O38bzZJSzQxTA/editing/profile"
box = lambda: [e for e in d.find_elements(By.CSS_SELECTOR, "div#textbox[contenteditable]") if e.is_displayed() and "Tell viewers about your channel" in (e.get_attribute("aria-label") or "")][0]
try:
    d.get(URL); time.sleep(10); b = box()
    before = b.text; print("current description starts:", before[:60].replace("\n", " "))
    d.execute_script("arguments[0].focus(); document.execCommand('selectAll'); document.execCommand('insertText', false, arguments[1]);", b, text); time.sleep(2)
    d.save_screenshot(str(ROOT / "logs" / "channel_desc_typed.png"))
    if DRY: print("DRY: typed, not published (logs/channel_desc_typed.png)"); raise SystemExit
    pub = [e for e in d.find_elements(By.CSS_SELECTOR, "ytcp-button, button") if e.is_displayed() and e.text.strip() == "Publish"][0]
    d.execute_script("arguments[0].click()", pub); time.sleep(6)
    d.get(URL); time.sleep(10); now = box().text
    ok = "New Shorts every day" in now and "Instagram: https://www.instagram.com/codeandgravity" in now and "https://www.codeandgravity.me" in now
    print("published and read back OK" if ok else "READ-BACK FAILED: page shows " + repr(now[-120:]))
finally:
    d.quit()
