"""Schedule one long video on YouTube.  python tools/schedule_long.py cup1 "2027-01-02 17:00" ["title"]
Reads exports/long/long_<name>.mp4/.txt/_thumb.png; reuses youtube_upload.upload_video. Reads back nothing: check Studio after."""
import os, sys, time
sys.argv = [sys.argv[0], "v1"] + sys.argv[1:]            # youtube_upload reads argv[1] as the version
import youtube_upload as Y
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
name, slot = sys.argv[2], sys.argv[3]
title = sys.argv[4] if len(sys.argv) > 4 else "16 Countries, 1 Champion: Which Flag Fills First?"
ex = os.path.join(Y.SCRIPT_DIR, "exports", "long"); mp4 = f"{ex}/long_{name}.mp4"
desc = open(f"{ex}/long_{name}.txt", encoding="utf-8").read(); thumb = f"{ex}/long_{name}_thumb.png"
o = Options(); o.add_argument(f"--user-data-dir={Y.CHROME_PROFILE_PATH}"); o.add_argument(f"--profile-directory={Y.PROFILE_NAME}")
for a in ("--no-sandbox", "--disable-dev-shm-usage", "--remote-debugging-port=9222"): o.add_argument(a)
o.add_experimental_option("excludeSwitches", ["enable-automation"]); o.add_experimental_option("useAutomationExtension", False)
d = webdriver.Chrome(service=Y.chrome_service(), options=o)
try:
    Y.check_login(d); Y.upload_video(d, mp4, title, desc, schedule_dt=tuple(slot.split(" ")), thumbnail=thumb)
    print("SCHEDULED", title, slot)
finally:
    d.quit()
