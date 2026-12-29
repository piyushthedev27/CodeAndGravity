"""Upload ONE long video (e.g. a compilation from tools/compile.py --wide) to YouTube Studio, UNLISTED by default, with the saved upload login.
   python tools/upload_long.py exports/long/best_of_1_wide.mp4 "Title" exports/long/best_of_1_chapters.txt [--public]
The third argument is a text file used as the description. Unlisted = only people with the link can watch; make it public in Studio (or re-run with --public for a new upload) after you have watched it.
Reuses upload_video() from youtube_upload.py (same safety gate: the title must be in the dialog, the button must say Save/Publish)."""
import sys, time
sys.argv, args = sys.argv[:1], sys.argv[1:]
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import youtube_upload as yu

if len(args) < 3: raise SystemExit(__doc__)
video, title, desc_file = args[0], args[1], Path(args[2]).read_text(encoding="utf-8")
vis = "PUBLIC" if "--public" in args else "UNLISTED"
o = Options(); o.add_argument(f"--user-data-dir={yu.CHROME_PROFILE_PATH}"); o.add_argument(f"--profile-directory={yu.PROFILE_NAME}")
for a in ("--no-sandbox", "--disable-dev-shm-usage", "--remote-debugging-port=9261", "--window-size=1500,1300"): o.add_argument(a)
o.add_experimental_option("excludeSwitches", ["enable-automation"]); o.add_experimental_option("useAutomationExtension", False)
d = webdriver.Chrome(service=yu.chrome_service(), options=o)
try:
    yu.check_login(d); yu.upload_video(d, video, title, desc_file, None, vis); print(f"done: {title} ({vis})")
finally:
    time.sleep(3); d.quit()
