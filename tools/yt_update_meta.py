"""Push the title + description from config/status.<ver>.json onto videos that are ALREADY on YouTube (scheduled or public).
   python tools/yt_update_meta.py v1            # all videos whose YouTube title differs from status
   python tools/yt_update_meta.py v1 08 09      # only these ids
Finds each video in Studio by the title it currently has (status field `yt_title`), opens its edit page, sets title +
description, reads them back, clicks Save only if they match, then records the new `yt_title` + `yt_id`.
It never touches visibility or the schedule."""
import json, os, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ver = sys.argv[1] if len(sys.argv) > 1 else "v1"
only = sys.argv[2:]
sys.argv = ["youtube_upload.py", ver]
import youtube_upload as U                                    # reuse its Chrome profile + set_text_js
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
from chrome_driver import service as chrome_service

status_path = ROOT / "config" / f"status.{ver}.json"
status = json.loads(status_path.read_text(encoding="utf-8"))
todo = {k: v for k, v in status.items() if v.get("uploaded") and v.get("yt_title") != v["title"] and (not only or k in only)}
print("to update:", list(todo))
if not todo: raise SystemExit

o = Options(); o.add_argument(f"--user-data-dir={U.CHROME_PROFILE_PATH}"); o.add_argument("--profile-directory=AutomatedUpload")
o.add_argument("--no-sandbox"); o.add_argument("--disable-dev-shm-usage"); o.add_argument("--remote-debugging-port=9222"); o.add_argument("--window-size=1500,1000")
o.add_experimental_option("excludeSwitches", ["enable-automation"]); o.add_experimental_option("useAutomationExtension", False)
d = webdriver.Chrome(service=chrome_service(), options=o)
(ROOT / "qa_out").mkdir(exist_ok=True)

def box(sel): return d.find_element(By.CSS_SELECTOR, sel)
def text(sel): return d.execute_script("return arguments[0].innerText;", box(sel)).strip()

try:
    d.get("https://studio.youtube.com/"); time.sleep(5)
    cid = d.current_url.split("/channel/")[1].split("/")[0]
    for num, v in todo.items():
        d.get(f"https://studio.youtube.com/channel/{cid}/videos/short"); time.sleep(9)
        rows = d.find_elements(By.XPATH, "//ytcp-video-row")
        row = next((r for r in rows if v.get("yt_title") and v["yt_title"] in r.text), None) or next((r for r in rows if v["title"] in r.text), None)   # new videos have no yt_title yet
        if not row: print(f"{num}: video not found in Studio (looked for {v.get('yt_title') or v['title']!r}) - skipped"); continue
        href = row.find_element(By.CSS_SELECTOR, "a#video-title").get_attribute("href")
        d.get(href); time.sleep(7)
        U.set_text_js(d, box("#title-textarea #textbox"), v["title"])
        U.set_text_js(d, box("#description-textarea #textbox"), v["description"])
        got_t, got_d = text("#title-textarea #textbox"), text("#description-textarea #textbox")
        if got_t != v["title"].strip() or got_d != v["description"].strip():
            d.save_screenshot(str(ROOT / "qa_out" / f"meta_mismatch_{num}.png")); print(f"{num}: text did not stick - NOT saving"); continue
        d.execute_script("arguments[0].click();", box("#save")); time.sleep(6)
        ok = d.execute_script("return document.querySelector('#save').getAttribute('aria-disabled');") == "true"
        d.save_screenshot(str(ROOT / "qa_out" / f"meta_saved_{num}.png"))
        print(f"{num}: {'saved' if ok else 'clicked Save but button still active - check'}: {v['title']}")
        if ok:
            v["yt_title"] = v["title"]; v["yt_id"] = href.split("/video/")[1].split("/")[0]
            status_path.write_text(json.dumps(status, indent=4, ensure_ascii=False), encoding="utf-8")
finally:
    d.quit()
