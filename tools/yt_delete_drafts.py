"""Delete UNFINISHED DRAFTS (visibility 'Draft') of our own failed uploads in YouTube Studio, matched by title number.
   python tools/yt_delete_drafts.py 23 24 25 --dry     # opens the delete dialog for the first match, screenshots it, does NOT confirm
   python tools/yt_delete_drafts.py 23 24 25           # deletes every Draft whose title ends with 'Loop Physics #<n>'
Only rows whose status is 'Draft' are touched: a scheduled or published video can never match. Each deletion is read back (the draft row must be gone)."""
import os, re, sys, time
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from chrome_driver import service as chrome_service

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent; (ROOT / "logs").mkdir(exist_ok=True)
DRY = "--dry" in sys.argv; nums = [a for a in sys.argv[1:] if a.isdigit()]
if not nums: raise SystemExit(__doc__)
o = Options(); o.add_argument(f"--user-data-dir={ROOT / 'automation_profile'}"); o.add_argument("--profile-directory=AutomatedUpload")
for a in ("--no-sandbox", "--disable-dev-shm-usage", "--remote-debugging-port=9255", "--window-size=1500,1400"): o.add_argument(a)
o.add_experimental_option("excludeSwitches", ["enable-automation"]); o.add_experimental_option("useAutomationExtension", False)
d = webdriver.Chrome(service=chrome_service(), options=o)
LIST = "https://studio.youtube.com/channel/UCBdYaXe_y7O38bzZJSzQxTA/videos/short"
ROWS = r"""return [...document.querySelectorAll('ytcp-video-row')].map((r, i) => ({i, text: r.innerText, draft: /\bDraft\b/.test(r.innerText) && !/Scheduled|Published|Public/.test(r.innerText.split('\n').slice(0, 14).join(' '))}));"""
def draft_rows():
    d.get(LIST); time.sleep(9)
    return [r for r in d.execute_script(ROWS) if r["draft"] and re.search(r"Loop Physics #(%s)\b" % "|".join(nums), r["text"])]
def click_text(css, text, timeout=8):
    end = time.time() + timeout
    while time.time() < end:
        els = [e for e in d.find_elements(By.CSS_SELECTOR, css) if e.is_displayed() and e.text.strip().lower() == text.lower()]
        if els: d.execute_script("arguments[0].click()", els[0]); return True
        time.sleep(0.5)
    return False
try:
    rows = draft_rows(); print(f"{len(rows)} matching draft(s):", [re.search(r"Loop Physics #\d+", r['text']).group(0) for r in rows])
    for _ in range(len(rows)):
        cur = draft_rows()
        if not cur: break
        r = d.find_elements(By.CSS_SELECTOR, "ytcp-video-row")[cur[0]["i"]]
        title = re.search(r"Loop Physics #\d+", cur[0]["text"]).group(0)
        d.execute_script("arguments[0].scrollIntoView({block:'center'})", r); ActionChains(d).move_to_element(r).perform(); time.sleep(1.5)   # the row's buttons appear on hover
        opt = d.execute_script("return arguments[0].querySelector('ytcp-icon-button[aria-label=\"Options\"]')", r)
        if not opt:
            d.save_screenshot(str(ROOT / "logs" / "draft_fail.png")); raise SystemExit("options button not found; see logs/draft_fail.png")
        d.execute_script("arguments[0].click()", opt); time.sleep(1.5)
        if not click_text("tp-yt-paper-item, ytcp-text-menu tp-yt-paper-item", "Delete forever"): raise SystemExit("'Delete forever' item not found")
        time.sleep(2); d.save_screenshot(str(ROOT / "logs" / "draft_dialog.png"))
        dlg = d.execute_script("""const els = [...document.querySelectorAll('*')].filter(e => e.innerText && e.innerText.startsWith('Permanently delete this draft video?') && e.innerText.includes('I understand that deleting a draft') && e.offsetParent !== null);
            els.sort((a, b) => a.innerText.length - b.innerText.length); return els.length ? els[0].innerText : '';""")
        print(f"dialog for {title}:", dlg.replace("\n", " | ")[:200])
        if "draft video" not in dlg or "0 views" not in dlg: raise SystemExit("this is not the 'delete a draft with 0 views' dialog: stopped without deleting")
        if DRY: print("DRY: not confirming"); break
        d.execute_script("""const l = [...document.querySelectorAll('*')].filter(e => e.children.length === 0 && /I understand that deleting a draft/.test(e.innerText || '') && e.offsetParent !== null)[0]; if (l) l.click();""")
        time.sleep(1)
        if not click_text("ytcp-button, button", "Delete draft video"): raise SystemExit("'Delete draft video' button not found or still disabled")
        time.sleep(4); print(f"deleted draft {title}", flush=True)
    if not DRY: print("drafts left:", len(draft_rows()))
finally:
    d.quit()
