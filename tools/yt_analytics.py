"""Read-only snapshot of YouTube Studio analytics (last 28 days) using the saved upload login (automation_profile/).
   python tools/yt_analytics.py          -> prints the key numbers, saves the raw page text to logs/analytics_<date>_{overview,audience}.txt
Opens a Chrome window for ~40 s (close nothing by hand). It only reads; it never clicks Edit/Publish. Studio changes its pages often, so if a number
is missing, open the saved .txt. Not available through Studio's pages here: 'viewed vs swiped away' (Studio -> Analytics -> Advanced mode)."""
import os, re, sys, time
from datetime import date
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from chrome_driver import service as chrome_service

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent; OUT = ROOT / "logs"; OUT.mkdir(exist_ok=True)
o = Options(); o.add_argument(f"--user-data-dir={ROOT / 'automation_profile'}"); o.add_argument("--profile-directory=AutomatedUpload")
for a in ("--no-sandbox", "--disable-dev-shm-usage", "--remote-debugging-port=9229", "--window-size=1500,1300"): o.add_argument(a)
o.add_experimental_option("excludeSwitches", ["enable-automation"]); o.add_experimental_option("useAutomationExtension", False)
d = webdriver.Chrome(service=chrome_service(), options=o)
stamp = date.today().isoformat(); texts = {}

def grab(name):
    time.sleep(10); texts[name] = d.execute_script("return document.body.innerText")
    (OUT / f"analytics_{stamp}_{name}.txt").write_text(texts[name], encoding="utf-8")

try:
    d.get("https://studio.youtube.com"); time.sleep(7)                     # direct analytics URLs give 'Oops'; click through the menu instead
    d.execute_script("arguments[0].click()", d.find_elements(By.CSS_SELECTOR, 'a[href*="/analytics"]')[0]); grab("overview")
    tab = [e for e in d.find_elements(By.CSS_SELECTOR, "a,button,[role=tab],tp-yt-paper-tab,yt-formatted-string") if e.text.strip() == "Audience"]
    if tab: d.execute_script("arguments[0].click()", tab[0]); grab("audience")
finally:
    d.quit()

t = texts.get("overview", ""); a = texts.get("audience", "")
find = lambda pat, s, g=1: (re.search(pat, s, re.S).group(g).strip() if re.search(pat, s, re.S) else "n/a")
print(f"Period:        {find(r'(\w{3} \d+ – \w{3} \d+, \d{4})', t)}")
print(f"Views:         {find(r'got ([\d,]+) views', t)}")
print(f"Watch hours:   {find(r'Watch time \(hours\)\n([\d.,]+)', t)}")
print(f"Subscribers:   total {find(r'Realtime.*?\n(\d[\d,]*)\nSubscribers', t)}   change {find(r'Subscribers\n([+\-]\d+)', t)}")
print(f"Views, 48 h:   {find(r'([\d,]+)\nViews · Last 48 hours', t)}")
print("Top content (title | avg view duration | views):")
for m in re.finditer(r"\n\d+\n(.+?)\n[A-Z][a-z]{2} \d+, \d{4}\n(?:Recent upload\n)?([\d:]+)\n\(([\d.]+%)\)\n([\d,]+)", t): print(f"  {m.group(1)[:55]:55} | {m.group(2)} ({m.group(3)}) | {m.group(4)}")
print("Audience: new viewers", find(r"New viewers\n([\d.]+%)", a), "| from subscribers (watch time)", find(r"Subscribed\n.*?([\d.]+%)", a))
print("  devices:", re.findall(r"(Mobile phone|TV|Tablet|Computer)\n([\d.]+%)", a))
g = a[a.find("Top geographies"):][:300] if "Top geographies" in a else ""
print("  countries:", re.findall(r"\n([A-Z][A-Za-z ]+)\n[\t\n ]*([\d.]+%)", g)[:5])
