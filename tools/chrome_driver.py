"""Chrome driver for the Selenium tools. Normal path: webdriver_manager (checks online for the right driver). If that check fails (no internet, or the host is blocked) it uses a driver that
is already saved in ~/.wdm whose major version matches the installed Chrome, so the tools keep working offline. Usage: `from chrome_driver import service as chrome_service`
then `webdriver.Chrome(service=chrome_service(), options=o)`."""
import re, subprocess
from pathlib import Path
from selenium.webdriver.chrome.service import Service

def _chrome_version():
    try:
        out = subprocess.run(["reg", "query", r"HKCU\Software\Google\Chrome\BLBeacon", "/v", "version"], capture_output=True, text=True).stdout
        return re.search(r"(\d+)\.(\d+)\.(\d+)\.(\d+)", out).groups()
    except Exception: return None

def service():
    try:
        from webdriver_manager.chrome import ChromeDriverManager
        return Service(ChromeDriverManager().install())
    except Exception as e:
        found = sorted(Path.home().glob(".wdm/drivers/chromedriver/*/*/chromedriver-*/chromedriver.exe"), key=lambda p: [int(x) for x in re.findall(r"\d+", p.parts[-3])])
        ver = _chrome_version(); major = ver[0] if ver else None
        same = [p for p in found if major and p.parts[-3].split(".")[0] == major]
        pick = (same or found or [None])[-1]
        if not pick: raise RuntimeError(f"no Chrome driver available offline ({e})")
        print(f"[chrome_driver] online check failed, using saved driver {pick.parts[-3]} (Chrome {'.'.join(ver) if ver else '?'})", flush=True)
        return Service(str(pick))
